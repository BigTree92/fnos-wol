# Wol Magic fnOS (`fnos_wol`)

Home Assistant **custom integration** for the **fnos_tw03** NAS gateway (远程WOL唤醒).

Turns PCs managed by the gateway into HA **switch** entities over the **LAN only** (`http://<NAS>:8185`).

| | |
|--|--|
| **Domain** | `fnos_wol` (not the built-in `wol`) |
| **Gateway** | fnos_tw03 app `com.wol.tw03` (远程WOL唤醒) on fnOS · port **8185** |
| **Transport** | Local HTTP only — no cloud account, no `X-User-Token` |
| **Auth** | Gateway **LAN admin password** + **API Token** (Bearer) |
| **Entities** | One **switch** per PC: ON = reachable (ping), turn_on = WOL, turn_off = power (default `shutdown`) |

> **State meaning:** `ON` means the host answered ICMP/TCP probes — it is **not** a guaranteed power-on signal. Sleeping PCs may show OFF.

## Gateway install (fnOS)

This integration requires the **fnos_tw03** gateway app (`com.wol.tw03`, 远程WOL唤醒) running on your fnNAS. The gateway exposes a **LAN-only HTTP API on port 8185**.

### What is fnOS / `.fpk`?

**fnOS** (飞牛 OS) is a NAS operating system (fnOS.cn). On fnOS, third-party apps are distributed as **`.fpk` packages** (similar to a `.deb` / app bundle) and installed from the desktop **应用中心 (App Center)** — including **本地安装 / manual install** of a local file. You do **not** need Docker or Home Assistant to run the gateway; the gateway is a normal fnOS app on the NAS.

### Steps

1. Download `fnos_tw03-prod.fpk` from [Releases](https://github.com/BigTree92/fnos-wol/releases).
2. On the fnOS desktop: open **应用中心** → install the package (本地安装).
3. Open the app once and **set the admin password** (first login, ≥8 characters).
4. In the app toolbar, open **🔑 HA Token** → **复制** the API Token (use **重置** only if you need to invalidate the old one).
5. Confirm the gateway: `http://<NAS-IP>:8185/api/health` → `{"status":"ok", ...}`.
6. In Home Assistant: **Settings → Devices & Services → Add Integration → Wol Magic fnOS** → enter NAS **IP** and **远程WOL唤醒 TOKEN** (port stays **8185**, not shown in the form).

Port **8185** is the gateway's local HTTP server (not the Wol cloud).

LAN only — no cloud account. Protected APIs return **401** without a valid session cookie or `Authorization: Bearer <token>`.

> If you do not have an fnOS device, this integration cannot be used: the gateway **is** the fnOS app (`.fpk`), not a Home Assistant add-on.

## Installation

### HACS / Marketplace

Settings → **Marketplace** (HACS) → integrations → search **Wol Magic fnOS** (after this repository is listed).

### Custom repository

Marketplace → ⋮ → **Add custom repository** → `BigTree92/fnos-wol` → category **Integration**.

### Manual

Copy `custom_components/fnos_wol` into your HA config `custom_components/`, restart HA, then **Settings → Devices & Services → Add Integration → Wol Magic fnOS**.

Fill in:

| Field | Value |
|-------|--------|
| 主机 / IP | NAS LAN IP |
| **请输入 远程WOL唤醒 TOKEN** | Token from gateway **🔑 HA Token** dialog |

Port is fixed to **8185** (not shown). Validation uses `GET /api/health` plus `GET /api/pc-devices` (fails with `invalid_auth` if the token is wrong).

If you change/reset the token in the gateway, update it under **集成 → 配置 → 选项** (LAN Token) or remove and re-add the integration.

## Options

| Option | Default | Description |
|--------|---------|-------------|
| `scan_interval` | 30 | List + ping interval (10–300 s) |
| `power_action_off` | `shutdown` | `shutdown` \| `sleep` \| `reboot` \| `hibernate` |
| `lan_token` | (from setup) | Update LAN Token after gateway reset |

## Gateway API used

| Action | Endpoint |
|--------|----------|
| Discover | `GET /api/pc-devices` |
| State | `GET /api/pc-devices/{id}/ping` |
| Turn on | `POST /api/pc-devices/{id}/wol` |
| Turn off | `POST /api/pc-devices/{id}/power` `{action}` |

All of the above require LAN auth (Bearer token). The integration **never stores** `ssh.password` from the gateway.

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
