# Wol Magic fnOS (`fnos_wol`)

Home Assistant **custom integration** for the **fnos_tw03** NAS gateway (远程WOL唤醒).

Turns PCs managed by the gateway into HA **switch** entities over the **LAN only** (`http://<NAS>:8185`).

| | |
|--|--|
| **Domain** | `fnos_wol` (not the built-in `wol`) |
| **Gateway** | fnos_tw03 app `com.wol.tw03` (远程WOL唤醒) on fnOS · port **8185** |
| **Transport** | Local HTTP only — no cloud account, no `X-User-Token` |
| **Entities** | One **switch** per PC: ON = reachable (ping), turn_on = WOL, turn_off = power (default `shutdown`) |

> **State meaning:** `ON` means the host answered ICMP/TCP probes — it is **not** a guaranteed power-on signal. Sleeping PCs may show OFF.

## Gateway install (fnOS)

This integration requires the **fnos_tw03** gateway app (`com.wol.tw03`, 远程WOL唤醒) running on your fnNAS. The gateway exposes a **LAN-only HTTP API on port 8185**.

1. Download `fnos_tw03-prod.fpk` from [Releases](https://github.com/BigTree92/fnos-wol/releases).
2. On fnOS: install the package (应用中心 / 本地安装).
3. Open the app and confirm: `http://<NAS-IP>:8185/api/health` → `{"status":"ok"}`.
4. In Home Assistant: Settings → Devices & Services → Add Integration
   → **Wol Magic fnOS** → enter NAS IP and port **8185**.

Port **8185** is the gateway's local HTTP server (not the Wol cloud).

LAN only — no cloud account.

## Installation

### HACS / Marketplace

Settings → **Marketplace** (HACS) → integrations → search **Wol Magic fnOS** (after this repository is listed).

### Custom repository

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
LICENSE                          # MIT
.github/workflows/validate.yml   # HACS + hassfest
```

## License

[MIT](LICENSE) © 2026 BigTree92
