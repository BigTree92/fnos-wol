"""Switch entities: one per PC on the fnos_tw03 gateway."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import FnosApiError, PcDevice
from .const import CONFIRM_PINGS_S, CONF_POWER_OFF, DOMAIN
from .coordinator import FnosCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: callback,
) -> None:
    """Set up PC switches from a config entry."""
    coordinator: FnosCoordinator = hass.data[DOMAIN][entry.entry_id]
    known: set[str] = set()

    @callback
    def _add_new() -> None:
        current = set(coordinator.data or {})
        new = current - known
        if not new and known:
            return
        if new:
            async_add_entities(
                FnosPcSwitch(coordinator, entry, pc_id)
                for pc_id in sorted(new)
            )
            known.update(new)

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class FnosPcSwitch(CoordinatorEntity[FnosCoordinator], SwitchEntity):
    """One PC as a switch: ON = reachable, turn_on = WOL, turn_off = power."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: FnosCoordinator,
        entry: ConfigEntry,
        pc_id: str,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._pc_id = pc_id
        gw = coordinator.entry.data.get("host", "gw")
        self._attr_unique_id = f"fnos_wol_{coordinator.entry.unique_id or gw}_{pc_id}"
        pc = (coordinator.data or {}).get(pc_id)
        self._attr_name = pc.name if pc else pc_id
        self._attr_translation_key = "pc"
        # 设备/实体默认图标（实体注册 icon 为空时前端可能不显示）
        self._attr_icon = "mdi:desktop-tower"
        self._optimistic: bool | None = None
        self._attr_available = True

    @property
    def device_info(self) -> DeviceInfo:
        host = self.coordinator.host
        port = self.coordinator.port
        gw_id = self.coordinator.entry.unique_id or f"{host}:{port}"
        pc = (self.coordinator.data or {}).get(self._pc_id)
        return DeviceInfo(
            identifiers={(DOMAIN, f"{gw_id}:{self._pc_id}")},
            name=pc.name if pc else self._pc_id,
            manufacturer="Wol Magic",
            model=pc.wake_via if pc else None,
            via_device=(DOMAIN, gw_id),
            configuration_url=f"http://{host}:{port}/",
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        pc = (self.coordinator.data or {}).get(self._pc_id)
        if not pc:
            return {}
        attrs: dict[str, Any] = {
            "probe": "reachability",
            "wake_via": pc.wake_via,
            "mac": pc.mac,
            "ip": pc.ip,
        }
        if pc.raw:
            attrs.update({k: v for k, v in pc.raw.items() if k != "ssh"})
        return attrs

    @property
    def is_on(self) -> bool | None:
        if self._optimistic is not None:
            return self._optimistic
        pc = (self.coordinator.data or {}).get(self._pc_id)
        if pc is None:
            return None
        return pc.online

    @property
    def available(self) -> bool:
        if not super().available:
            return False
        return self._pc_id in (self.coordinator.data or {})

    async def async_turn_on(self, **kwargs: Any) -> None:
        try:
            await self.coordinator.client.async_wol(self._pc_id)
        except FnosApiError as err:
            self._optimistic = None
            raise
        self._optimistic = True
        self.async_write_ha_state()
        await self._async_confirm_ping(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        action = str(
            self._entry.options.get(CONF_POWER_OFF, "shutdown")
        )
        try:
            await self.coordinator.client.async_power(self._pc_id, action)
        except FnosApiError as err:
            self._optimistic = None
            raise
        self._optimistic = False
        self.async_write_ha_state()
        await self._async_confirm_ping(False)

    async def _async_confirm_ping(self, expect_on: bool) -> None:
        """Re-ping after WOL/power; clear optimistic when observed state matches or timeout."""
        import asyncio

        for delay in CONFIRM_PINGS_S:
            await asyncio.sleep(delay)
            if not self.hass.is_running:
                return
            try:
                online = await self.coordinator.client.async_ping(self._pc_id)
            except FnosApiError:
                continue
            if online is None:
                continue
            if online == expect_on:
                self._optimistic = None
                await self.coordinator.async_request_refresh()
                return
        # timeout: trust reachability again
        self._optimistic = None
        await self.coordinator.async_request_refresh()
