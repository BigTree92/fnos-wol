# Wol Magic fnOS (`fnos_wol`)

Home Assistant **custom integration** for the **fnos_tw03** NAS gateway (远程WOL唤醒).

Turns PCs managed by the gateway into HA **switch** entities over the **LAN only** (`http://<NAS>:8185`).

| | |
|--|--|
| **Domain** | `fnos_wol` (not the built-in `wol`) |
| **Gateway** | [Wol_Magic fnos_tw03](https://github.com/BigTree92/Wol_Magic) · app `com.wol.tw03` · port **8185** |
| **Transport** | Local HTTP only — no cloud account, no `X-User-Token` |
| **Entities** | One **switch** per PC: ON = reachable (ping), turn_on = WOL, turn_off = power (default `shutdown`) |

> **State meaning:** `ON` means the host answered ICMP/TCP probes — it is **not** a guaranteed power-on signal. Sleeping PCs may show OFF.

## Installation

### Marketplace / HACS (after merge)

Settings → **Marketplace** (HACS) → integrations → search **Wol Magic fnOS**.

### Custom repository (before merge)

Marketplace → ⋮ → **Add custom repository** → `BigTree92/fnos-wol` → category **Integration**.

### Manual

Copy `custom_components/fnos_wol` into your HA config `custom_components/`, restart HA, then **Settings → Devices & Services → Add Integration → Wol Magic fnOS**.

Enter the NAS **IP** and port **8185**. Validation calls `GET /api/health`.

## Options

| Option | Default | Description |
|--------|---------|-------------|
| `scan_interval` | 30 | List + ping interval (10–300 s) |
| `power_action_off` | `shutdown` | `shutdown` \| `sleep` \| `reboot` \| `hibernate` |

## Gateway API used

| Action | Endpoint |
|--------|----------|
| Discover | `GET /api/pc-devices` |
| State | `GET /api/pc-devices/{id}/ping` |
| Turn on | `POST /api/pc-devices/{id}/wol` |
| Turn off | `POST /api/pc-devices/{id}/power` `{action}` |

The integration **never stores** `ssh.password` from the gateway.

PCs with `wake_via` = `wol_pc` / `controlled` / `esp32` may fail on power-off (cloud path inside the gateway); the switch surfaces the error and does **not** flip state.

## Development

Repo layout (this repository root):

```
custom_components/fnos_wol/
hacs.json
README.md
.github/workflows/validate.yml   # HACS + hassfest
```

Source of truth inside the Wol_Magic monorepo: `device/fnos_tw03/ha/`.

## License

See repository / upstream project.
