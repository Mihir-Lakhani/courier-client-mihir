"""Custom exceptions raised by the courier client."""


class CourierError(Exception):
    """Base exception for courier client errors."""


class BadRequest(CourierError):
    """The courier rejected the request with HTTP 400."""


class AuthenticationError(CourierError):
    """Authentication or access failed with HTTP 401 or 403."""


class ShipmentNotFound(CourierError):
    """Raised when the courier returns HTTP 404 for a shipment."""


class ConflictError(CourierError):
    """The request conflicts with the shipment's current state."""


class CancellationNotAllowed(ConflictError):
    """The shipment cannot be cancelled because it was already picked up."""


class ValidationFailed(CourierError):
    """Keep the server's validation information alongside the error message."""

    def __init__(self, message: str, details: object = None) -> None:
        super().__init__(message)
        self.details = details


class RateLimited(CourierError):
    """Keep the retry waiting time supplied by the courier, when available."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class ServerError(CourierError):
    """The courier returned a server failure."""


class UpstreamTimeout(CourierError):
    """The courier request timed out."""


class UpstreamUnavailable(CourierError):
    """A connection to the courier could not be established."""


class IdempotencyKeyAbsentInHeader(CourierError):
    pass
