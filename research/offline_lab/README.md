# Offline laboratory A–I

Run locally: python research/offline_lab/pilot.py input.csv new-result.json

CSV columns: date,open_pln,close_pln,A,B,C,F. A/B/C/F are externally prepared binary signals known by session close; blank means abstain. No source data is bundled. D is 20-session momentum; E is five-session decline exceeding 3%; G requires three positive signals; H is passive; I weights positive cumulative prior signal scores after at least 20 observations. All nine start with PLN 100000 independently. Decisions use next session open. Output is exclusive-create to avoid overwriting existing results.

This is an exploratory single-instrument prototype, NOT a validated walk-forward test. Fractional units and 15 bps one-way costs are illustrative. No broker or paper-game integration. External signal provenance and publication times are not yet enforced. F is only a placeholder for externally generated signals, not minute event-driven execution. I is a simple adaptive baseline, not calibrated probability or nested walk-forward. H is the same-instrument baseline, not yet a market-matched multi-asset benchmark. No holdout results or real data are supplied.

Before empirical evaluation: enforce point-in-time provenance, FX and corporate actions, immutable prediction records, missing-session checks, independent evaluation and chronological development/validation/holdout splits. Develop 2016–2020, validate 2021–2023, freeze 2024–2025; use 2026 only if previously untouched or prospective. Require reliable minute data for F, calibrated probabilities and nested validation for I, realistic costs, liquidity and uncertainty. Pilot ten independently selected cases before scaling. Never use results to place orders.
