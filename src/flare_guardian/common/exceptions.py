"""Custom exceptions for FlareGuardian."""


class FlareGuardianError(Exception):
    """Base exception for FlareGuardian errors."""
    pass


class RPCConnectionError(FlareGuardianError):
    """RPC connection failed."""
    pass


class FTSOFeedNotFound(FlareGuardianError):
    """FTSO feed not found."""
    pass


class FDCVerificationError(FlareGuardianError):
    """FDC verification failed."""
    pass


class PlasmaTransactionError(FlareGuardianError):
    """Plasma transaction error."""
    pass
