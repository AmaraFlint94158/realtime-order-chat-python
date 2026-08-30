import os
import time
from typing import Any, Dict


# This marker names the capability used by publish() below.
REALTIME_PUBLISH_CAPABILITY = "realtime.publish"


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def request(self, method: str, path: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        import requests

        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        for attempt in range(3):
            response = requests.request(method=method, url=f"{self.base_url}{path}", json=payload, headers=headers, timeout=15)
            envelope = response.json()
            if response.status_code == 429 and attempt < 2:
                delay = float(response.headers.get("Retry-After", 2 ** attempt))
                time.sleep(delay)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
            if response.status_code >= 500:
                raise InfraiError("SERVER_RESPONSE", envelope, response.status_code)
            return envelope.get("data", {})
        raise InfraiError("RATE_LIMITED", {"path": path}, 429)

    def create_channel(self, channel: str) -> Dict[str, Any]:
        return self.request("POST", "/v1/realtime/channel/create", {"channel": channel, "type": "presence", "vendor": "ably"})

    def issue_token(self, client_id: str, channel: str) -> Dict[str, Any]:
        return self.request("POST", "/v1/realtime/token/issue", {"client_id": client_id, "channels": [channel], "capabilities": ["subscribe", "publish"], "ttl_seconds": 3600})

    def publish(self, channel: str, event: str, data: Dict[str, Any], account_id: str) -> Dict[str, Any]:
        return self.request("POST", "/v1/realtime/publish", {"channel": channel, "event": event, "data": data, "account_id": account_id})
