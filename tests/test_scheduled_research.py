"""Offline regression checks for the scheduled, broker-free jobs."""
import json
from datetime import datetime, timedelta
from pathlib import Path
import subprocess
import sys
import unittest

from tradingagents.agents.daily_market_scan import WARSAW, scan
from tradingagents.agents.news_event_watch import watch
from tradingagents.agents.paper_game_report import build_report
from tradingagents.agents.paper_game_runner import run_game
from tradingagents.agents.paper_portfolio import PaperPortfolio

ROOT = Path(__file__).resolve().parents[1] / "paper-game"
NOW = datetime(2026, 12, 14, 20, tzinfo=WARSAW)


class ScheduledResearch(unittest.TestCase):
    def test_no_llm_import(self):
        subprocess.run([sys.executable, "-c", """
import sys
sys.modules['langchain_core'] = None
from tradingagents.agents import daily_market_scan, news_event_watch, paper_game_runner, paper_game_report
"""], check=True, cwd=ROOT.parent)

    def test_scan(self):
        bars = [dict(date=(NOW.date()-timedelta(days=i)).isoformat(), close=200-i,
                     volume=10000) for i in range(90, 0, -1)]
        result = scan(now=NOW, fetcher=lambda symbol: bars)
        self.assertEqual(result["status"], "OBSERVATIONS_READY")
        self.assertEqual(result["transactions_submitted"], 0)

    def test_missing_data(self):
        def offline(*args, **kwargs):
            raise ConnectionError
        self.assertEqual(scan(now=NOW, fetcher=offline)["status"], "DATA_REVIEW_REQUIRED")
        self.assertEqual(watch(now=NOW, fetcher=offline)["status"], "DATA_REVIEW_REQUIRED")

    def test_news(self):
        result = watch(now=NOW, fetcher=lambda **kw: [dict(title="Test", url="https://example.org")])
        self.assertTrue(all(t["article_count"] == 1 for t in result["topics"]))
        self.assertFalse(result["broker_connected"])

    def test_replay(self):
        report = build_report(ROOT)
        ledger = PaperPortfolio.load(ROOT / "portfolio.json")
        self.assertEqual(report["confirmed_paper_transactions"], len(ledger.transactions))
        self.assertEqual(report["real_orders"], 0)
        if report["latest_session"]:
            self.assertTrue(all(t["date"] <= report["latest_session"] for t in ledger.transactions))

    def test_repeated_valuation(self):
        ledger = PaperPortfolio.load(ROOT / "portfolio.json")
        strategy = json.loads((ROOT / "strategy.json").read_text())
        def price(symbol, day):
            return dict(symbol=symbol, date=str(day), close_native="100", volume=10,
                        executable=False, source="fixture")
        def rate(ccy, day):
            return dict(ccy=ccy, date=str(day), pln_per_unit="1", source="fixture")
        for _ in range(2):
            result = run_game(ledger, strategy, now=NOW, close_loader=price, fx_loader=rate)
            self.assertEqual(result["errors"], [])
            self.assertEqual(result["fills"], [])
            self.assertIsNotNone(result["valuation"])
            self.assertFalse(result["trade_executed"])
