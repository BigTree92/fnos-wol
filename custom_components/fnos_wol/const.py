"""Constants for the fnos_wol (Wol Magic fnOS) integration."""

DOMAIN = "fnos_wol"

DEFAULT_PORT = 8185
DEFAULT_SCAN_INTERVAL = 30  # seconds
MIN_SCAN_INTERVAL = 10
MAX_SCAN_INTERVAL = 300

CONF_HOST = "host"
CONF_PORT = "port"
CONF_LAN_TOKEN = "lan_token"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_POWER_OFF = "power_action_off"

POWER_OFF_ACTIONS = ("shutdown", "sleep", "reboot", "hibernate")

# wake_via values from fnos_tw03 gateway
WAKE_VIA_LAN = "lan"
WAKE_VIA_ESP32 = "esp32"
WAKE_VIA_WOL_PC = "wol_pc"
WAKE_VIA_CONTROLLED = "controlled"

# ping online: true/false → ON/OFF; null → unavailable
PING_TIMEOUT = 15.0  # seconds, gateway probe can take ~1.5s + overhead
HTTP_TIMEOUT = 30.0

# after turn_on/turn_off, re-ping to confirm (WOL needs time to boot)
CONFIRM_PINGS_S = (5, 15, 30)
