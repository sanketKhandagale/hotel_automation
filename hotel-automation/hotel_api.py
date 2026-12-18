
import time
import requests

from hotel_config import BASE_URL, HEADERS, MAX_RETRIES


class HotelAPI:

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.last_request_time = 0
        self.minimum_interval = 0.25

    def wait_for_rate_limit(self):

        elapsed = time.monotonic() - self.last_request_time

        if elapsed < self.minimum_interval:
            time.sleep(self.minimum_interval - elapsed)

        self.last_request_time = time.monotonic()

    def request(self, method, endpoint, data=None):

        method = method.upper()

        attempts = MAX_RETRIES if method == "GET" else 1

        for attempt in range(attempts):

            self.wait_for_rate_limit()

            try:
                response = self.session.request(
                    method,
                    f"{BASE_URL}/{endpoint}",
                    json=data,
                    timeout=15
                )

                if (
                    method == "GET"
                    and response.status_code in (
                        429, 500, 502, 503, 504
                    )
                ):

                    retry_after = response.headers.get(
                        "Retry-After"
                    )

                    try:
                        wait = float(retry_after)
                    except (TypeError, ValueError):
                        wait = min(2 ** attempt, 8)

                    print(
                        f"GET server busy. Retrying in {wait}s..."
                    )

                    if attempt < attempts - 1:
                        time.sleep(wait)
                        continue

                response.raise_for_status()

                if not response.content:
                    return {}

                return response.json()

            except requests.RequestException as error:

                if attempt == attempts - 1:
                    print(
                        f"{method} {endpoint} failed:",
                        error
                    )
                    return None

                if method == "GET":
                    wait = min(2 ** attempt, 8)

                    print(
                        f"GET connection error. "
                        f"Retrying in {wait}s..."
                    )

                    time.sleep(wait)

                else:
                    print(
                        f"POST {endpoint} not confirmed:",
                        error
                    )
                    return None

        return None

    def get(self, endpoint):
        return self.request("GET", endpoint)

    def post(self, endpoint, data):
        return self.request("POST", endpoint, data)


api = HotelAPI()
