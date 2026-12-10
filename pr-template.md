## Summary

- Add **Wol Magic fnOS** (`fnos_wol`) integration
- Turns PCs managed by the fnos_tw03 NAS gateway into Home Assistant switches
- LAN-only: `http://<NAS>:8185` (no cloud account required)

## Checklist

- [x] I've read the [HACS documentation](https://hacs.xyz/docs)
- [x] I've checked there isn't an [existing pull request](https://github.com/hacs/default/pulls) for this
- [x] I've tested the integration with the latest available version of Home Assistant (or the version documented in the README)
- [x] The repository is **not** an archived repository
- [x] The `hacs.json` file is correct
- [x] The `manifest.json` file is correct
- [ ] Brand icon submitted to `home-assistant/brands` (or `brand/icon.png` in integration) — **see note below**

## Links

- **Repository:** https://github.com/BigTree92/fnos-wol
- **Release:** (paste after creating GitHub Release)
- **HACS Action:** (paste workflow run URL after green)
- **hassfest Action:** (paste workflow run URL after green)

## Notes

- Domain **`fnos_wol`** does not collide with Home Assistant’s built-in **`wol`** integration.
- Brand icon: `custom_components/fnos_wol/brand/icon.png` (also consider a PR to `home-assistant/brands`).
