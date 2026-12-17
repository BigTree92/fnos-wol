"""LAN HTTP client for fnos_tw03 gateway (port 8185, no auth)."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

import aiohttp
from homeassistant.exceptions import HomeAssistantError

from .const import HTTP_TIMEOUT, PING_TIMEOUT


class FnosApiError(HomeAssistantError):
    """Gateway returned an error or unexpected payload."""


@dataclass
class PcDevice:
    """Sanitized PC record — never keep ssh.password."""

    id: str
    name: str
    mac: str = ""
    ip: str = ""
    wake_via: str = "lan"
    source_ssh: bool = False
    online: bool | None = None
    raw: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "PcDevice":
        """Build from GET /api/pc-devices item; drop secrets."""
        return cls(
            id=str(data.get("id") or ""),
            name=str(data.get("name") or data.get("id") or ""),
            mac=str(data.get("mac") or ""),
            ip=str(data.get("ip") or ""),
            wake_via=str(data.get("wake_via") or "lan"),
            source_ssh=bool(data.get("source_ssh")),
            raw={
                k: data.get(k)
                for k in ("code_id", "wol_target_id", "controlled_source_id")
                if data.get(k) is not None
            },
        )


class FnosLanClient:
    """Minimal async client for the fnos_tw03 LAN HTTP API."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        host: str,
        port: int,
        lan_token: str | None = None,
    ) -> None:
        self._session = session
        self._base = f"http://{host}:{port}"
        self._token = (lan_token or "").strip() or None

    def _headers(self) -> dict[str, str]:
        if not self._token:
            return {}
        return {"Authorization": f"Bearer {self._token}"}

    async def _req(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        timeout: float = HTTP_TIMEOUT,
    ) -> Any:
        url = f"{self._base}{path}"
        try:
            async with self._session.request(
                method,
                url,
                json=json_body,
                headers=self._headers(),
                timeout=aiohttp.ClientTimeout(total=timeout),
            ) as resp:
                text = await resp.text()
                if resp.status == 401:
                    raise FnosApiError(
                        "HTTP 401: unauthorized — set LAN Token in integration options"
                    )
                if resp.status >= 400:
                    # gateway uses Chinese/English error strings in body
                    raise FnosApiError(f"HTTP {resp.status}: {text[:200]}")
                if not text:
                    return {}
                try:
                    import json as _json

                    return _json.loads(text)
                except ValueError as err:
                    raise FnosApiError(f"Invalid JSON from {path}") from err
        except TimeoutError as err:
            raise FnosApiError(f"Timeout: {path}") from err
        except aiohttp.ClientError as err:
            raise FnosApiError(f"Connect error: {err}") from err

    async def async_health(self) -> dict[str, Any]:
        data = await self._req("GET", "/api/health")
        if not isinstance(data, dict) or data.get("status") != "ok":
            raise FnosApiError(f"Bad health: {data}")
        return data

    async def async_list_pcs(self) -> list[PcDevice]:
        data = await self._req("GET", "/api/pc-devices")
        if not isinstance(data, list):
            raise FnosApiError("pc-devices is not a list")
        out: list[PcDevice] = []
        for item in data:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            out.append(PcDevice.from_api(item))
        return out

    async def async_ping(self, pc_id: str) -> bool | None:
        """true=online, false=offline, null=unknown (no ip)."""
        data = await self._req(
            "GET", f"/api/pc-devices/{pc_id}/ping", timeout=PING_TIMEOUT
        )
        if not isinstance(data, dict):
            return None
        online = data.get("online")
        if online is True:
            return True
        if online is False:
            return False
        return None

    async def async_wol(self, pc_id: str) -> None:
        data = await self._req("POST", f"/api/pc-devices/{pc_id}/wol", json_body={})
        if isinstance(data, dict) and data.get("ok") is False:
            raise FnosApiError(str(data.get("error") or "WOL failed"))

    async def async_power(self, pc_id: str, action: str) -> None:
        data = await self._req(
            "POST",
            f"/api/pc-devices/{pc_id}/power",
            json_body={"action": action},
        )
        if isinstance(data, dict) and data.get("ok") is False:
            raise FnosApiError(str(data.get("error") or "power failed"))

    async def async_ping_many(
        self, pc_ids: list[str], concurrency: int = 8
    ) -> dict[str, bool | None]:
        """Parallel ping; gateway probes are sequential-ish but sockets are remote."""
        sem = asyncio.Semaphore(max(1, concurrency))
        result: dict[str, bool | None] = {}

        async def one(pid: str) -> None:
            async with sem:
                try:
                    result[pid] = await self.async_ping(pid)
                except FnosApiError:
                    result[pid] = None

        await asyncio.gather(*(one(pid) for pid in pc_ids))
        return result
