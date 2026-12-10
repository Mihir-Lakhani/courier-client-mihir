"""Custom exceptions raised by the courier client."""


class CourierError(Exception):
    """Base exception for courier client errors."""


class ShipmentNotFound(CourierError):
    """Raised when the courier returns HTTP 404 for a shipment."""


class CancellationNotAllowed(CourierError):
    """noting"""
