"""DataUpdateCoordinator: PC list + parallel ping."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import FnosApiError, FnosLanClient, PcDevice
from .const import CONF_LAN_TOKEN, CONF_PORT, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class FnosCoordinator(DataUpdateCoordinator[dict[str, PcDevice]]):
    """Holds pc_id → PcDevice with online flags."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        host = entry.data["host"]
        port = int(entry.data.get(CONF_PORT, 8185))
        lan_token = str(entry.options.get(CONF_LAN_TOKEN) or "").strip()
        if not lan_token:
            lan_token = str(entry.data.get(CONF_LAN_TOKEN) or "").strip()
        interval = int(
            entry.options.get("scan_interval", DEFAULT_SCAN_INTERVAL)
        )
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{host}",
            update_interval=timedelta(seconds=interval),
        )
        self.client = FnosLanClient(
            async_get_clientsession(hass), host, port, lan_token or None
        )
        self.host = host
        self.port = port

    async def _async_update_data(self) -> dict[str, PcDevice]:
        try:
            await self.client.async_health()
            pcs = await self.client.async_list_pcs()
        except FnosApiError as err:
            raise UpdateFailed(str(err)) from err
        online = await self.client.async_ping_many([p.id for p in pcs])
        for pc in pcs:
            pc.online = online.get(pc.id)
        return {pc.id: pc for pc in pcs}
