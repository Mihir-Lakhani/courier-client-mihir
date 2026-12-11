import os
from collections.abc import Iterator
from datetime import date, datetime

import requests

from courier_client.errors import (
    AuthenticationError,
    BadRequest,
    CancellationNotAllowed,
    ConflictError,
    CourierError,
    RateLimited,
    ServerError,
    ShipmentNotFound,
    UpstreamTimeout,
    UpstreamUnavailable,
    ValidationFailed,
)
from courier_client.models import Shipment, ShipmentRequest, Tracking
from courier_client.retry import retry


class FastShipClient:

    def __init__(
        self,
        base_url: str,
        token: str | None = None,
        timeout: tuple[float, float] = (3.05, 10),
    ) -> None:

        self.base_url = base_url

        if token is None:
            token = os.getenv("FASTSHIP_TOKEN")

        if not token:
            raise ValueError("Pass a token or set a FASTSHIP_TOKEN")

        self.token = token

        self.timeout = timeout

        self.session = requests.Session()

        self.session.headers.update(
            {
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/json",
                "User-Agent": "courier-client/0.1.0",
            }
        )

    @classmethod
    def from_env(cls) -> "FastShipClient":
        url = os.getenv("FASTSHIP_BASE_URL", "https://api.fastship.example/v1")
        return cls(url)

    def safe_headers(self) -> dict[str, str | bytes]:
        headers = dict(self.session.headers)
        headers["Authorization"] = "Bearer ********"
        return headers

    def create_shipment(
        self, request: ShipmentRequest, idempotency_key: str
    ) -> Shipment:
        """Book a shipment and return its details."""

        payload = {
            "order_id": request.order_id,
            "consignee": request.consignee,
            "phone": request.phone,
            "pincode": request.pincode,
            "weight_g": request.weight_g,
            "cod_amount": str(request.cod_amount),
        }

        url = f"{self.base_url.rstrip('/')}/shipments"
        response = self._request(
            "POST", url, json=payload, headers={"Idempotency-Key": idempotency_key}
        )

        if response.status_code != 201:
            raise ValueError("Expected code 201 when created")

        data = response.json()

        return Shipment(
            awb=data["awb"],
            status=data["status"],
            eta=date.fromisoformat(data["eta"]),
        )

    def track(self, awb: str) -> Tracking:
        """Return shipment status and the latest event as a Tracking object.

        Raise ShipmentNotFound when the courier returns HTTP 404.
        """

        url = f"{self.base_url.rstrip('/')}/shipments/{awb}"

        response = self._request("GET", url)

        if response.status_code != 200:
            raise ValueError("Expected status code 200 for tracking")

        data = response.json()
        if data["events"]:
            latest_event = data["events"][0]
        else:
            raise ValueError("There are no events in the Response")

        for event in data["events"]:
            if datetime.fromisoformat(latest_event["ts"]) < datetime.fromisoformat(
                event["ts"]
            ):
                latest_event = event

        return Tracking(
            awb,
            status=data["status"],
            last_event=f"{latest_event['note']} at {latest_event['location']}",
        )

    def update_address(self, awb: str, address: str) -> bool:
        """Update the delivery pincode and return True on HTTP 200."""

        payload: dict[str, object] = {"pincode": address}

        url = f"{self.base_url.rstrip('/')}/shipments/{awb}/address"

        response = self._request("PUT", url, json=payload)

        if response.status_code != 200:
            raise ValueError("Expected status code 200 for address update")

        return True

    def cancel(self, awb: str) -> bool:
        """Cancel a shipment and return True on HTTP 204 without reading JSON."""

        url = f"{self.base_url.rstrip('/')}/shipments/{awb}"

        response = self._request("DELETE", url)

        if response.status_code != 204:
            raise ValueError("Expected status code 204 for cancellation")

        return True

    def _request(
        self,
        method: str,
        url: str,
        json: dict[str, object] | None = None,
        headers: dict[str, str] | None = None,
        params: dict[str, str | int] | None = None,
    ) -> requests.Response:
        """Send a request and translate failures into courier exceptions."""

        try:

            # response = self.session.request(
            #     method=method,
            #     url=url,
            #     json=json,
            #     headers=headers,
            #     timeout=self.timeout,
            # )

            response = retry(
                session=self.session,
                method=method,
                url=url,
                timeout=self.timeout,
                json=json,
                headers=headers,
                params=params,
            )

        except requests.exceptions.Timeout:
            raise UpstreamTimeout("FastShip request timed out") from None
        except requests.exceptions.ConnectionError:
            raise UpstreamUnavailable("Could not connect to FastShip") from None

        status = response.status_code
        if 200 <= status < 300:
            return response

        try:
            error = response.json()["error"]
        except (requests.exceptions.JSONDecodeError, KeyError, TypeError):
            error = {}

        if not isinstance(error, dict):
            error = {}

        default_message = f"FastShip returned HTTP {status} for {url}"
        message = str(error.get("message", default_message))

        if status == 400:
            raise BadRequest(message)
        elif status in (401, 403):
            raise AuthenticationError(message)
        elif status == 404:
            raise ShipmentNotFound(message)
        elif status == 409 and error.get("code") == "ALREADY_PICKED_UP":
            raise CancellationNotAllowed(message)
        elif status == 409:
            raise ConflictError(message)
        elif status == 422:
            raise ValidationFailed(message, details=error)
        elif status == 429:
            try:
                retry_after = float(response.headers["Retry-After"])
            except (KeyError, ValueError):
                retry_after = None
            raise RateLimited(message, retry_after=retry_after)
        elif status in (500, 502, 503, 504):
            raise ServerError(message)

        raise CourierError(message)

    def iter_shipments(
        self, status: str | None = None, page_size: int = 100
    ) -> Iterator[Shipment]:
        """Fetch one page at a time and yield each shipment."""

        if page_size <= 0:
            raise ValueError("Page size must be greater than zero")

        url = f"{self.base_url.rstrip('/')}/shipments"
        page: int | None = 1

        while page is not None:
            params: dict[str, str | int] = {"page": page, "page_size": page_size}
            if status is not None:
                params["status"] = status

            response = self._request("GET", url, params=params)
            if response.status_code != 200:
                raise ValueError("Expected status code 200 for listing shipments")

            data = response.json()
            for item in data["items"]:
                yield Shipment(
                    awb=item["awb"],
                    status=item["status"],
                    eta=date.fromisoformat(item["eta"]),
                )

            page = data["next_page"]


if __name__ == "__main__":
    client = FastShipClient.from_env()

    print(client.base_url)
    print(client.timeout)
    print(client.safe_headers())

    for shipment in client.iter_shipments(page_size=2):
        print(shipment)

    # To request shipments one at a time without a for loop:
    # shipments = client.iter_shipments(page_size=2)
    # print(next(shipments))  # First shipment
    # print(next(shipments))  # Second shipment
    # print(next(shipments))  # Third shipment; fetches the next page if needed

    client.session.close()
