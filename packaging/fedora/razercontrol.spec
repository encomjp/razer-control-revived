Name:           razercontrol-revived
Version:        0.3.7
Release:        1%{?dist}
Summary:        Razer Laptop Control - Revived

License:        GPLv2
URL:            https://github.com/encomjp/razer-control-revived

# Rust binaries are already stripped; skip debuginfo generation
%global debug_package %{nil}
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  rust
BuildRequires:  cargo
BuildRequires:  dbus-devel
BuildRequires:  libusb1-devel
BuildRequires:  hidapi-devel
BuildRequires:  gtk4-devel
BuildRequires:  libadwaita-devel
BuildRequires:  systemd-devel
BuildRequires:  glib2-devel
BuildRequires:  graphene-devel
BuildRequires:  pango-devel
BuildRequires:  cairo-devel
BuildRequires:  gdk-pixbuf2-devel

Requires:       dbus
Requires:       hidapi
Requires:       gtk4
Requires:       libadwaita

%description
A Linux userspace application to control Razer Blade laptops. No kernel modules (DKMS) required!
Features a modern GTK4/libadwaita interface for fan control, power modes, keyboard lighting, and battery health optimization.

%prep
%autosetup

%build
cd razer_control_gui
cargo build --release

%install
rm -rf $RPM_BUILD_ROOT
install -D -m 755 razer_control_gui/target/release/razer-settings $RPM_BUILD_ROOT%{_bindir}/razer-settings
install -D -m 755 razer_control_gui/target/release/razer-cli $RPM_BUILD_ROOT%{_bindir}/razer-cli
install -D -m 755 razer_control_gui/target/release/daemon $RPM_BUILD_ROOT%{_bindir}/razer-daemon
install -D -m 644 razer_control_gui/data/gui/com.encomjp.razer-settings.desktop $RPM_BUILD_ROOT%{_datadir}/applications/com.encomjp.razer-settings.desktop
install -D -m 644 razer_control_gui/data/gui/icon.png $RPM_BUILD_ROOT%{_datadir}/pixmaps/com.github.encomjp.razercontrol.png
install -D -m 644 razer_control_gui/data/gui/icon.png $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/512x512/apps/com.github.encomjp.razercontrol.png
install -D -m 644 razer_control_gui/data/devices/laptops.json $RPM_BUILD_ROOT%{_datadir}/razercontrol/laptops.json
install -D -m 644 razer_control_gui/data/udev/99-hidraw-permissions.rules $RPM_BUILD_ROOT%{_udevrulesdir}/99-hidraw-permissions.rules
install -D -m 644 razer_control_gui/data/services/systemd/razercontrol.service $RPM_BUILD_ROOT%{_userunitdir}/razercontrol.service

%files
%{_bindir}/razer-settings
%{_bindir}/razer-cli
%{_bindir}/razer-daemon
%{_datadir}/applications/com.encomjp.razer-settings.desktop
%{_datadir}/pixmaps/com.github.encomjp.razercontrol.png
%{_datadir}/icons/hicolor/512x512/apps/com.github.encomjp.razercontrol.png
%{_datadir}/razercontrol/laptops.json
%{_udevrulesdir}/99-hidraw-permissions.rules
%{_userunitdir}/razercontrol.service
%license LICENSE
%doc README.md

%post
udevadm control --reload-rules || :
udevadm trigger --subsystem-match=hidraw --action=change || :
%systemd_user_post razercontrol.service
# Enable for all users so daemon starts on login
systemctl --global enable razercontrol.service 2>/dev/null || :
# Start immediately for the installing user
if [ -n "$SUDO_USER" ]; then
    _UID=$(id -u "$SUDO_USER" 2>/dev/null)
    if [ -n "$_UID" ] && [ -d "/run/user/$_UID" ]; then
        su -s /bin/sh "$SUDO_USER" -c \
            "XDG_RUNTIME_DIR=/run/user/$_UID systemctl --user daemon-reload; \
             XDG_RUNTIME_DIR=/run/user/$_UID systemctl --user start razercontrol.service" \
            2>/dev/null || :
    fi
fi

%preun
%systemd_user_preun razercontrol.service
if [ $1 -eq 0 ]; then
    systemctl --global disable razercontrol.service 2>/dev/null || :
fi

%postun
%systemd_user_postun_with_restart razercontrol.service

%changelog
* Tue Dec 01 2026 EncomJP <encomjp@users.noreply.github.com> - 0.3.7-1
- razer-settings: default to the GL renderer without Vulkan so opening the window no longer wakes a suspended NVIDIA dGPU (#42)

* Sat Sep 26 2026 EncomJP <encomjp@users.noreply.github.com> - 0.3.6-1
- Fix Silent power mode: send EC value 0x05 instead of 0x03, fall back to Custom Low/Low (#39)
- Fix daemon CPU spin after session D-Bus restart (#37)
- Reject out-of-range power mode values in the daemon
- Report power mode failures in razer-cli; fix package download docs

* Mon Sep 01 2026 EncomJP <encomjp@users.noreply.github.com> - 0.3.5-1
- Fix daemon: don't abort status response when BHO unsupported (Blade Pro 17 etc, #35)
- Make razer-settings GUI optional via Cargo feature and install.sh flag (#36)
- Docs: add EU banner, system requirements (glibc 2.39 / GTK 4.10)
- Update README title formatting

* Mon Jul 27 2026 EncomJP <encomjp@users.noreply.github.com> - 0.3.4-1
- Stop NVIDIA telemetry polling from waking runtime-suspended GPUs
- Replace recurring nvidia-smi calls with fail-closed sysfs monitoring

* Wed Jul 22 2026 EncomJP <encomjp@users.noreply.github.com> - 0.3.3-1
- Add thermal safety policy module for Blade 16 2025 (PID 02C6) with PID gating
- Add CI workflow (fmt + clippy + test)
- Add missing bho feature to Blade 17 2022 (PID 028B)
- Remove separator line from system monitor status bar
- Add Razer Blade 18 (2026) support
- Fix Blade 14 2025 fan mode handling
- Fix daemon panic on malformed laptops.json hex values
- Enable per-key RGB for Blade 14 2022
- Add support for Razer Blade 15 2022 Advanced
- Fix manual fan control for Blade 15 2021 Advanced
- Add boost feature and update fan speed for Blade 14 2021
- rustfmt + clippy cleanup across entire codebase

* Thu Mar 27 2026 EncomJP <encomjp@users.noreply.github.com> - 0.3.0~rc1-1
- Fix KDE Plasma 6 window not receiving focus on Wayland (demanding attention)
  Rename desktop file to com.encomjp.razer-settings.desktop matching GApplication ID
  Add StartupNotify=true and StartupWMClass for proper window-to-launcher association
- Fix git clone URL in documentation (remove unnecessary .git suffix)

* Mon Feb 09 2026 EncomJP <encomjp@users.noreply.github.com> - 0.2.6-1
- Fix panic inside panic hook during socket cleanup
- Fix potential panic from system time anomaly in get_millis()
- Fix panic during graceful shutdown socket cleanup

* Mon Feb 09 2026 EncomJP <encomjp@users.noreply.github.com> - 0.2.5-1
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

* Fri Feb 06 2026 EncomJP <encomjp@users.noreply.github.com> - 0.2.4-1
- Add 12 new Razer laptop models (Blade 15/16/18 2023-2025, Stealth 2015/2016, Studio Edition)
- Settings persistence: all settings saved to config and restored on boot
- Live sync between KDE widget and GUI app (2-second polling)
- Fix KDE widget AC/battery profile mismatch (reads now match write profile)
- Fix systemd user service (correct targets, binary paths, auto-create config dir)
- Fix DEB package systemd user service enablement
- Fix README troubleshooting commands for user service

* Thu Feb 06 2026 EncomJP <encomjp@users.noreply.github.com> - 0.2.1-1
- UI rework: native libadwaita widgets (SwitchRow, ComboRow, AlertDialog)
- Simplified CSS with Razer green accent on libadwaita defaults
- Remove legacy unused source files
- Add .deb package and Nix flake CI support

* Wed Feb 04 2026 EncomJP <encomjp@users.noreply.github.com> - 0.2.0-1
- Migrate to GTK4 with libadwaita modern UI
- Add status bar monitoring
- Add AMD hardware support

* Wed Feb 04 2026 EncomJP <encomjp@users.noreply.github.com> - 0.1.0-1
- Initial package
