class QuantHQError(Exception):
    """Base exception for QuantHQ."""


class ValidationError(QuantHQError):
    """Raised when data validation fails."""


class DataProviderError(QuantHQError):
    """Raised when a data provider fails to fetch data."""


class SymbolNotFoundError(QuantHQError):
    """Raised when a symbol is not found in the registry."""
