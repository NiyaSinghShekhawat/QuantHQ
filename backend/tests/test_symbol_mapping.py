from quanthq.data.providers.yfinance_provider import to_yfinance_symbol
from quanthq.database.models import Exchange


def test_nse_symbol_mapping() -> None:
    assert to_yfinance_symbol("RELIANCE", Exchange.NSE) == "RELIANCE.NS"


def test_bse_symbol_mapping() -> None:
    assert to_yfinance_symbol("RELIANCE", Exchange.BSE) == "RELIANCE.BO"
