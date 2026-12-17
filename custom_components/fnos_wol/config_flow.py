"""Config flow: host + LAN token, validated against /api/health + list."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FnosApiError, FnosLanClient
from .const import (
    CONF_LAN_TOKEN,
    CONF_POWER_OFF,
    CONF_SCAN_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    POWER_OFF_ACTIONS,
)

# 表单不暴露端口：固定默认 8185；只填主机 + Token
STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(CONF_LAN_TOKEN, default=""): str,
    }
)


async def _validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    port = int(data.get(CONF_PORT) or DEFAULT_PORT)
    token = str(data.get(CONF_LAN_TOKEN) or "").strip() or None
    client = FnosLanClient(
        async_get_clientsession(hass),
        str(data[CONF_HOST]),
        port,
        token,
    )
    health = await client.async_health()
    gw = health.get("gateway") or {}
    gw_id = str(gw.get("id") or f"{data[CONF_HOST]}:{port}")
    try:
        await client.async_list_pcs()
    except FnosApiError as err:
        if "401" in str(err):
            raise FnosApiError("unauthorized") from err
        raise
    # 入库固定默认端口，UI 不展示
    stored = {
        CONF_HOST: str(data[CONF_HOST]),
        CONF_PORT: port,
        CONF_LAN_TOKEN: str(data.get(CONF_LAN_TOKEN) or "").strip(),
    }
    return {
        "title": f"远程WOL唤醒 {data[CONF_HOST]}",
        "unique_id": gw_id,
        "data": stored,
    }


class FnosWolConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for fnos_wol."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await _validate_input(self.hass, user_input)
            except FnosApiError as err:
                if "401" in str(err) or "unauthorized" in str(err):
                    errors["base"] = "invalid_auth"
                else:
                    errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001 — surface as generic
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(info["unique_id"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=info["title"],
                    data=info["data"],
                )
        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return FnosWolOptionsFlow(config_entry)


class FnosWolOptionsFlow(config_entries.OptionsFlow):
    """scan_interval + power off action."""

    def __init__(self, entry: config_entries.ConfigEntry) -> None:
        self._entry = entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        if user_input is not None:
            # options 可覆盖/清空 token（data 里旧 token 仍优先若 options 为空）
            return self.async_create_entry(title="", data=user_input)
        current = self._entry.options
        data = self._entry.data
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=int(
                        current.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                    ),
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
                ),
                vol.Required(
                    CONF_POWER_OFF,
                    default=str(current.get(CONF_POWER_OFF, "shutdown")),
                ): vol.In(list(POWER_OFF_ACTIONS)),
                vol.Optional(
                    CONF_LAN_TOKEN,
                    default=str(
                        current.get(CONF_LAN_TOKEN)
                        or data.get(CONF_LAN_TOKEN)
                        or ""
                    ),
                ): str,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
