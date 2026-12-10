import os
from datetime import date, datetime

import requests

from courier_client.errors import CancellationNotAllowed, ShipmentNotFound
from courier_client.models import Shipment, ShipmentRequest, Tracking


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

        try:
            response = self.session.post(
                f"{self.base_url.rstrip('/')}/shipments",
                json=payload,
                headers={"Idempotency-Key": idempotency_key},
                timeout=self.timeout,
            )
        except requests.exceptions.Timeout:
            raise TimeoutError("FastShip request timed out") from None
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Could not connect to FastShip") from None

        response.raise_for_status()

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

        try:

            tracking_response = self.session.get(
                url=url, headers=self.session.headers, timeout=self.timeout
            )

        except requests.exceptions.Timeout:
            raise TimeoutError("FastShip request timed out") from None
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Could not connect to FastShip") from None

        if tracking_response.status_code == 200:

            data = tracking_response.json()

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

        elif tracking_response.status_code == 404:
            raise ShipmentNotFound(f"Shipment {awb} could not be found")

        else:
            tracking_response.raise_for_status()
            raise ValueError("Expected status code either 200 or 404")

    def update_address(self, awb: str, address: str) -> bool:

        payload = {"pincode": address}

        url = f"{self.base_url.rstrip('/')}/shipments/{awb}/address"

        try:

            response = self.session.put(
                url, json=payload, headers=self.session.headers, timeout=self.timeout
            )

            if response.status_code == 200:
                return True
            elif response.status_code == 404:
                raise ShipmentNotFound(f"Shipment {awb} could not be found")
            else:
                response.raise_for_status()
                raise ValueError("Expected status code either 200 or 404")

        except requests.exceptions.Timeout:
            raise TimeoutError("FastShip request timed out") from None
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Could not connect to FastShip") from None

    def cancel(self, awb: str) -> bool:

        url = f"{self.base_url.rstrip('/')}/shipments/{awb}"

        try:

            response = self.session.delete(
                url, headers=self.session.headers, timeout=self.timeout
            )

            if response.status_code == 204:
                return True
            elif response.status_code == 404:
                raise ShipmentNotFound(f"Shipment {awb} could not be found")
            elif response.status_code == 409:
                raise CancellationNotAllowed
            else:
                response.raise_for_status()
                raise ValueError("Expected status code either 204, 404 or 409")

        except requests.exceptions.Timeout:
            raise TimeoutError("FastShip request timed out") from None
        except requests.exceptions.ConnectionError:
            raise ConnectionError("Could not connect to FastShip") from None


if __name__ == "__main__":
    client = FastShipClient.from_env()

    print(client.base_url)
    print(client.timeout)
    print(client.safe_headers())

    client.session.close()
