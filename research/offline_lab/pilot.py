"""Offline single-instrument pilot. No broker, network or paper-game access."""
import csv, json, math, sys
from datetime import date
from pathlib import Path

IDS = "ABCDEFGHI"
INITIAL = 100000.0
COST = 0.0015  # illustrative one-way cost, not measured
def run(rows):
    cash = dict.fromkeys(IDS, INITIAL)
    units = dict.fromkeys(IDS, 0.0)
    peaks = cash.copy()
    dd = dict.fromkeys(IDS, 0.0)
    turnover = dict.fromkeys(IDS, 0.0)
    history = []
    pending = None
    prior = None
    scores = dict.fromkeys("ABCDEF", 0.0)
    observations = dict.fromkeys("ABCDEF", 0)
    ledger = []
    for r in rows:
        day = date.fromisoformat(r["date"])
        if prior is not None and day <= prior:
            raise ValueError("Dates must be strictly increasing")
        prior = day
        p = float(r["open_pln"])
        close = float(r["close_pln"])
        if not all(math.isfinite(x) and x > 0 for x in (p, close)):
            raise ValueError("Invalid price")
        if pending is not None:
            for k, target in pending.items():
                equity = cash[k] + units[k]*p
                delta = (equity*target/(1+COST) - units[k]*p) if target else -units[k]*p
                fee = abs(delta)*COST
                cash[k] -= delta + fee
                units[k] += delta/p
                turnover[k] += abs(delta)
                ledger.append(dict(date=str(day), strategy=k, notional=delta, fee=fee))
            # Only score previous decisions after their next open-to-close outcome.
            for k in scores:
                if pending[k] > 0:
                    scores[k] += close/p-1-2*COST
                    observations[k] += 1
        for k in IDS:
            equity = cash[k]+units[k]*close
            peaks[k] = max(peaks[k], equity)
            dd[k] = max(dd[k], 1-equity/peaks[k])
        history.append(close)
        # External signals must be known by this session close; missing = abstain.
        signals = {}
        for k in "ABCF":
            v = r.get(k, "")
            if v not in ("", "0", "1"):
                raise ValueError("Signals must be blank, 0 or 1")
            signals[k] = float(v or 0)
        signals["D"] = float(len(history)>=21 and close>history[-21])
        signals["E"] = float(len(history)>=6 and close<history[-6]*0.97)
        pending = {**signals, "G":float(sum(signals.values())>=3), "H":1.0}
        eligible = [k for k in scores if observations[k]>=20 and scores[k]>0]
        pending["I"] = (sum(signals[k]*scores[k] for k in eligible)/sum(scores[k] for k in eligible)) if eligible else 0.0
    if not history:
        raise ValueError("No data")
    return {"status":"exploratory_only", "sessions":len(history), "cost_assumption":COST,
            "results":{k:{"equity":cash[k]+units[k]*history[-1],"max_drawdown":dd[k],"turnover_pln":turnover[k]} for k in IDS},
            "ledger":ledger}

if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        result = run(csv.DictReader(f))
    out = Path(sys.argv[2])
    with out.open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False)
