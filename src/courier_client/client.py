import os

import requests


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


if __name__ == "__main__":
    client = FastShipClient.from_env()

    print(client.base_url)
    print(client.timeout)
    print(client.safe_headers())

    client.session.close()
