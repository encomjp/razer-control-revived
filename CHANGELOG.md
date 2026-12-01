# Changelog

## 0.3.7 (2026-12-01)

### Bug Fixes

- **razer-settings no longer wakes a suspended NVIDIA dGPU** — GTK's Vulkan
  renderer probed the GPUs on startup. razer-settings now defaults to
  `GSK_RENDERER=gl` and `GDK_DISABLE=vulkan`; both can still be overridden from
  the environment. Thanks @UnLovedCookie for the report and workaround (#42)

## 0.3.6 (2026-09-26)

### Bug Fixes

- **Silent power mode sent the wrong EC value** — Silent was sent to the EC as
  `0x03` (Battery Saver on current ECs, undefined on older ones), so the CPU ran
  uncapped and Silent behaved like Gaming. It is now sent as `0x05`, the value
  Synapse uses. If the EC doesn't latch `0x05`, the daemon falls back to Custom
  with CPU/GPU boost Low instead of leaving the previous profile active. Thanks
  @Astros52 for the measurements (#39)
- Fix daemon 100% CPU spin after the user session D-Bus restarts (GNOME
  logout/login) — the daemon now reconnects (#37)
- Daemon rejects out-of-range power mode / boost values instead of persisting
  them to the config and replaying them to the EC on every start
- `razer-cli write power` now reports when the daemon fails to apply a mode

### Docs

- Fix package download instructions: correct RPM file name
  (`razercontrol-revived-*.fc41`), add the `.deb`, drop the AppImage that
  releases no longer ship

## 0.3.5 (2026-09-01)

### Bug Fixes

- Fix daemon: don't abort status response when BHO unsupported — Blade Pro 17 (0279) and other devices without `bho` returned `None` for `GetBatteryHealthOptimizer`, breaking the entire status batch and forcing the client into a tight reconnect loop (#35)

### Improvements

- Make `razer-settings` GUI optional — new Cargo `gui` feature and `install.sh` flag allow installing daemon + CLI without GTK4/libadwaita dependencies (#36, thanks @jagozed)

### Docs

- Add European Union 12-gold-star 'Made in Europe · for everyone' banner (`assets/made-in-europe.svg`)
- Add system requirements (glibc 2.39 / GTK 4.10, Ubuntu 24.04+, Rust 1.85) and update README title formatting

## 0.3.4 (2026-07-27)

### Bug Fixes

- Stop GTK, tray, daemon, and KDE widget telemetry polling from invoking
  `nvidia-smi` and waking a runtime-suspended NVIDIA dGPU (#32)
- Read NVIDIA temperature, power, and utilization from sysfs only when the PCI
  device is bound to the NVIDIA driver and explicitly reports `active`

## 0.3.3 (2026-07-22)

### New

- Add thermal safety policy module for Blade 16 2025 (PID 02C6) — pure thermal
  decision engine with PID gating, validated EC protocol types, preflight
  sweep, failback state machine, and dGPU resume relatch. Adapted from
  @wsquarepa's `nextgen` fork with 51 unit tests.
- Add CI workflow (fmt + clippy + test) — all blocking
- Remove separator line from system monitor status bar

### Device Support

- Add Razer Blade 18 (2026) — thanks @iWalkingCorpse (#29)
- Add support for Razer Blade 15 2022 Advanced — thanks @quarterstar (#19)
- Enable per-key RGB for Blade 14 2022 — thanks @l3ifk (#23)
- Add boost feature and update fan speed for Blade 14 2021 — thanks @ejcupcake (#27)

### Bug Fixes

- Add missing `bho` feature to Blade 17 2022 (PID 028B)
- Fix Blade 14 2025 fan mode handling — thanks @changyun233 (#28)
- Fix manual fan control for Blade 15 2021 Advanced — thanks @costantinoai (#15)
- Fix daemon panic on malformed laptops.json hex values
- rustfmt + clippy cleanup: fixed 261 clippy warnings across entire codebase

## 0.3.0-rc1 (2026-03-27)

### Bug Fixes

- **KDE Plasma 6: window not receiving focus on Wayland** — On Plasma 6 (Wayland),
  the Razer Settings window would not receive focus or appear in Alt+Tab. Instead it
  showed as "demanding attention" (orange highlight) in the Task Manager widget.
  - **Root cause**: KWin matches windows to desktop entries using the Wayland `app_id`.
    GTK4 sets this to the GApplication ID (`com.encomjp.razer-settings`), but the
    installed desktop file was named `razer-settings.desktop`. KWin could not find
    `com.encomjp.razer-settings.desktop`, so startup notification failed.
  - **Fix**: Renamed desktop file to `com.encomjp.razer-settings.desktop` to match the
    GApplication ID. Added `StartupNotify=true` and `StartupWMClass=com.encomjp.razer-settings`
    for proper window-to-launcher association.
  - Updated all install scripts, CI workflows, packaging (RPM, DEB, AppImage, Nix, tarball).

- **Documentation: git clone URL** — Removed unnecessary `.git` suffix from clone
  commands in README and razer_control_gui README.

## 0.2.9

- Battery health optimization and charge limit controls
- System tray with live sensor monitoring (CPU/GPU temp, power, utilization)
- Close-to-tray behavior (app stays alive in background)
- KDE Plasma widget live sync improvements

## 0.2.6

- Fix panic inside panic hook during socket cleanup
- Fix potential panic from system time anomaly in get_millis()
- Fix panic during graceful shutdown socket cleanup

## 0.2.5

- Security: restrict daemon socket permissions to owner-only (0600)
- Fix buffer overflow in set_standard_effect params
- Fix array index panics in keyboard effect constructors
- Add bounds validation for AC state index in daemon commands
- Fix mutex poison cascade crashes in daemon threads
- Fix D-Bus connection panics with graceful fallback
- Fix HOME environment variable panic in config
- Fix brightness overflow when value exceeds 100
- Replace all unsafe JSON unwrap chains with proper error handling
- Fix deprecated glib::clone! syntax warnings
- Clean up all 46 compiler warnings (zero warnings now)

## 0.2.4

- Add 12 new Razer laptop models (Blade 15/16/18 2023-2025, Stealth 2015/2016, Studio Edition)
- Settings persistence: all settings saved to config and restored on boot
- Live sync between KDE widget and GUI app (2-second polling)
- Fix KDE widget AC/battery profile mismatch
- Fix systemd user service (correct targets, binary paths, auto-create config dir)
- Fix DEB package systemd user service enablement

## 0.2.1

- UI rework: native libadwaita widgets (SwitchRow, ComboRow, AlertDialog)
- Simplified CSS with Razer green accent on libadwaita defaults
- Remove legacy unused source files
- Add .deb package and Nix flake CI support

## 0.2.0

- Migrate to GTK4 with libadwaita modern UI
- Add status bar monitoring
- Add AMD hardware support

## 0.1.0

- Initial release
