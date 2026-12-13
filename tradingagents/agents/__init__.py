"""Keep standalone research jobs independent of the optional LLM stack."""
from importlib import import_module

_EXPORTS = {
    "create_fundamentals_analyst": ".analysts.fundamentals_analyst",
    "create_market_analyst": ".analysts.market_analyst",
    "create_news_analyst": ".analysts.news_analyst",
    "create_sentiment_analyst": ".analysts.sentiment_analyst",
    "create_portfolio_manager": ".managers.portfolio_manager",
    "create_research_manager": ".managers.research_manager",
    "create_bear_researcher": ".researchers.bear_researcher",
    "create_bull_researcher": ".researchers.bull_researcher",
    "create_aggressive_debator": ".risk_mgmt.aggressive_debator",
    "create_conservative_debator": ".risk_mgmt.conservative_debator",
    "create_neutral_debator": ".risk_mgmt.neutral_debator",
    "AgentState": ".state",
    "InvestDebateState": ".state",
    "RiskDebateState": ".state",
    "create_trader": ".trader.trader"
}
__all__ = list(_EXPORTS)


def __getattr__(name):
    if name not in _EXPORTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(_EXPORTS[name], __name__), name)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()) | set(__all__))
