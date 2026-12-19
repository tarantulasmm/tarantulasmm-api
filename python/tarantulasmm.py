"""Minimal Python client for the TarantulaSMM API (v2).

No third-party dependencies: uses only the Python standard library.
Docs: https://tarantulasmm.com/api
"""

import json
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://tarantulasmm.com/api/v2"


class TarantulaSMMError(Exception):
    """Raised when the API returns {"error": "..."} or a non-JSON response."""


class TarantulaSMM:
    def __init__(self, api_key, api_url=API_URL, timeout=30):
        if not api_key:
            raise ValueError("api_key is required")
        self.api_key = api_key
        self.api_url = api_url
        self.timeout = timeout

    def _request(self, action, **params):
        data = {"key": self.api_key, "action": action}
        for name, value in params.items():
            if value is None:
                continue
            if isinstance(value, (list, tuple)):
                value = ",".join(str(v) for v in value)
            data[name] = value
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(
            self.api_url,
            data=body,
            headers={"User-Agent": "tarantulasmm-api-python/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            # Errors such as a wrong key come with an HTTP error status and a JSON body.
            raw = err.read().decode("utf-8", "replace")
        try:
            result = json.loads(raw)
        except ValueError:
            raise TarantulaSMMError("Invalid JSON response: " + raw[:200])
        if isinstance(result, dict) and "error" in result and len(result) == 1:
            raise TarantulaSMMError(result["error"])
        return result

    # Service list
    def services(self):
        return self._request("services")

    # Add order. Extra fields (comments, usernames, runs, interval, ...)
    # can be passed as keyword arguments, depending on the service type.
    def add_order(self, service, link=None, quantity=None, **extra):
        return self._request(
            "add", service=service, link=link, quantity=quantity, **extra
        )

    # Order status (one order)
    def status(self, order_id):
        return self._request("status", order=order_id)

    # Order status (up to 100 orders)
    def multi_status(self, order_ids):
        return self._request("status", orders=order_ids)

    # Create refill (one order)
    def refill(self, order_id):
        return self._request("refill", order=order_id)

    # Create refill (up to 100 orders)
    def multi_refill(self, order_ids):
        return self._request("refill", orders=order_ids)

    # Refill status (one refill)
    def refill_status(self, refill_id):
        return self._request("refill_status", refill=refill_id)

    # Refill status (up to 100 refills)
    def multi_refill_status(self, refill_ids):
        return self._request("refill_status", refills=refill_ids)

    # Cancel orders (up to 100)
    def cancel(self, order_ids):
        return self._request("cancel", orders=order_ids)

    # Account balance
    def balance(self):
        return self._request("balance")
