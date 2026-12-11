import random
import time

import requests


def retry(
    session: requests.Session,
    method: str,
    url: str,
    timeout: tuple[float, float],
    json: dict[str, object] | None = None,
    headers: dict[str, str] | None = None,
    params: dict[str, str | int] | None = None,
) -> requests.Response:
    """Send a request with up to three attempts when retries are safe."""

    retry_after = None
    attempts = 3

    can_retry = method.upper() in ("GET", "PUT", "DELETE")
    if method.upper() == "POST":
        can_retry = headers is not None and "Idempotency-Key" in headers

    while attempts:

        if retry_after:
            time.sleep(retry_after)
            retry_after = None
        else:
            if attempts == 3:
                time.sleep(0)
            elif attempts == 2:
                time.sleep(0.5 + 0.5 * random.uniform(0.0, 0.2))
            elif attempts == 1:
                time.sleep(1 + 1 * random.uniform(0.0, 0.2))

        try:
            response = session.request(
                method=method.upper(),
                url=url,
                json=json,
                headers=headers,
                timeout=timeout,
                params=params,
            )
        except requests.exceptions.Timeout:
            if not can_retry or attempts == 1:
                raise

            attempts -= 1
            continue
        except requests.exceptions.ConnectionError:
            if not can_retry or attempts == 1:
                raise

            attempts -= 1
            continue

        if not can_retry:
            return response

        status = response.status_code

        if 200 <= status < 300:
            return response

        elif status == 500:
            break

        elif status == 429:
            try:
                retry_after = float(response.headers["Retry-After"])
            except (KeyError, ValueError):
                pass

        elif status in (502, 503, 504):
            try:
                retry_after = float(response.headers["Retry-After"])
            except (KeyError, ValueError):
                pass
            attempts -= 1
            continue

        else:
            break

        attempts -= 1

    return response
