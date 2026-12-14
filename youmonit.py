"""Small client for the YouMonit API (https://www.youmonit.com).

One file, standard library only. Copy it into your project or use it as a
starting point for your own client.

API reference: https://www.youmonit.com/docs
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Iterator

BASE = "https://api.youmonit.com/api/v2"


class YouMonitError(Exception):
    """A failed call. `status` is the HTTP status: 401 bad key, 403 missing
    scope, 404 not found, 422 invalid input or a limit of the plan."""

    def __init__(self, message: str, status: int = 0):
        super().__init__(message)
        self.status = status


class YouMonit:
    def __init__(self, api_key: str | None = None, timeout: int = 20):
        self.api_key = api_key or os.environ.get("YOUMONIT_API_KEY", "")
        if not self.api_key:
            raise ValueError("Pass an API key or set YOUMONIT_API_KEY.")
        self.timeout = timeout

    # ---- account -------------------------------------------------------
    def me(self) -> dict:
        """The account (workspace) the key belongs to. Scope: read:members."""
        return self.request("GET", "/me")["account"]

    # ---- monitors ------------------------------------------------------
    def monitors(self, **filters: Any) -> dict:
        """One page of monitors. Filters: page, per_page, type, status, tag."""
        return self.request("GET", "/monitors", query=filters)

    def all_monitors(self, **filters: Any) -> Iterator[dict]:
        """Every monitor, page after page."""
        page = 1
        while True:
            res = self.monitors(page=page, per_page=100, **filters)
            yield from res["monitors"]
            if not res.get("pagination", {}).get("has_more"):
                return
            page += 1

    def monitor(self, monitor_id: int) -> dict:
        return self.request("GET", f"/monitors/{monitor_id}")["monitor"]

    def create_monitor(self, type: str, name: str, target: str, **more: Any) -> dict:
        """Create a monitor. Scope: write:monitors.
        `more` takes interval_seconds, timeout_seconds, port, retries, config."""
        body = {"type": type, "name": name, "target": target, **more}
        return self.request("POST", "/monitors", body=body)["monitor"]

    def update_monitor(self, monitor_id: int, **changes: Any) -> dict:
        """Change a monitor; pass only the fields to change."""
        return self.request("PATCH", f"/monitors/{monitor_id}", body=changes)["monitor"]

    def pause_monitor(self, monitor_id: int) -> dict:
        return self.update_monitor(monitor_id, is_paused=True)

    def resume_monitor(self, monitor_id: int) -> dict:
        return self.update_monitor(monitor_id, is_paused=False)

    def delete_monitor(self, monitor_id: int) -> None:
        """Delete a monitor for good."""
        self.request("DELETE", f"/monitors/{monitor_id}")

    def checks(self, monitor_id: int, page: int = 1, per_page: int = 20) -> dict:
        """Recent check results of a monitor, newest first."""
        return self.request("GET", f"/monitors/{monitor_id}/checks",
                            query={"page": page, "per_page": per_page})

    def uptime(self, monitor_id: int, period: str = "24h") -> dict:
        """Uptime over 24h, 7d, 30d or 90d: {count, avg_ms, uptime_pct}."""
        return self.request("GET", f"/monitors/{monitor_id}/uptime",
                            query={"period": period})["uptime"]

    # ---- incidents -----------------------------------------------------
    def incidents(self, **filters: Any) -> dict:
        """One page of incidents, newest first. Scope: read:incidents.
        Filters: page, per_page, status, monitor_id, tag."""
        return self.request("GET", "/incidents", query=filters)

    def incident(self, incident_id: int) -> dict:
        return self.request("GET", f"/incidents/{incident_id}")["incident"]

    def acknowledge_incident(self, incident_id: int) -> None:
        """Mark an incident as being handled. Scope: write:incidents."""
        self.request("POST", f"/incidents/{incident_id}/acknowledge")

    # ---- transport -----------------------------------------------------
    def request(self, method: str, path: str, query: dict | None = None,
                body: dict | None = None) -> dict:
        url = BASE + path
        if query:
            url += "?" + urllib.parse.urlencode({k: v for k, v in query.items() if v is not None})
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "User-Agent": "youmonit-api-python-example/1.0",
        }
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                raw = res.read()
        except urllib.error.HTTPError as e:
            # Errors come as {"error": "what went wrong"}.
            try:
                message = json.loads(e.read()).get("error", f"HTTP {e.code}")
            except (ValueError, AttributeError):
                message = f"HTTP {e.code}"
            raise YouMonitError(message, e.code) from None
        except urllib.error.URLError as e:
            raise YouMonitError(f"Request failed: {e.reason}") from None
        return json.loads(raw) if raw else {}
