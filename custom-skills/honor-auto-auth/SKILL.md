---
name: honor-auto-auth
description: "Auto-authenticate Google logins on the Honor X8 phone over wireless ADB from the ThinkPad: unlock by PIN, tap Yes-it-is-me on sign-in prompts, match the two-digit number, read TOTP codes. Use when a Google login needs the phone tap or authenticator code."
---

# Honor Auto-Auth

## What this is

A daemon on the control host watches the Honor X8 phone over wireless ADB and confirms Google sign-in prompts on it without any agent per login. It unlocks the phone by PIN, taps "Sí, soy yo" on the yes/no prompt, taps the two-digit number the login side relays, and reads TOTP codes from Google Authenticator through a relay. A watchdog on this VM relaunches it if it dies. The code lives in the monorepo under `ops/honor-auth/` and this skill only references it, never duplicates it.

**Control host: HP CPU since 2026-12-01** (Rubén's order 2026-11-30 22:28 MST relaunching the watchdog; the ThinkPad is off on battery and that route is forbidden). HP CPU arrives with no Python, no adb and PowerShell possibly broken (.NET v4 missing): deploy with `bash ops/honor-auth/watcher/install-hpcpu.sh [--launch]` (embeddable Python 3.13 + platform-tools + code under `C:\HonorAuth`, cmd-native, no PowerShell), launch with `bash ops/honor-auth/watcher/launch-daemon.sh` (default host hp-cpu; `--host thinkpad` keeps the old route). Transport is `ops/mesh/mux.py`, not `mesh.py` (its :3130 proxy flaps). The daemon reads `HONOR_ADB`/`HONOR_READER` from its environment (the launcher sets them per host).

## Requirements

- Read `docs/HONOR_ADB.md` first for the ADB channel, its pairing history and its limits. Read `docs/HONOR_AUTO_AUTH.md` for the architecture, the exact relay contracts, the measured latencies and the known limits. Read `docs/CHALLENGE_SYSTEM.md` for the unified challenge system (one entry point, failover/pivot per challenge type) and `ops/honor-auth/LIVE_TEST_2026-11-29.md` for its live-test status.

- Reach the control host (HP CPU since 2026-12-01) with `python3 ops/mesh/mux.py run hp-cpu <command>`, as the mesh-access skill describes (mux, not mesh.py — its :3130 proxy flaps). The phone is reachable only from the control host over LAN 192.168.1.0/24. This VM has no adb installed and cannot reach the phone directly. (ThinkPad route retained: `HONOR_HOST=thinkpad`, `mux.py run thinkpad`.)

- Confirm the phone answers before doing anything else. Run `adb devices` on the ThinkPad and expect `192.168.1.94:37901 device`. If the serial is missing or the state is not `device`, follow the reconnection procedure in `docs/HONOR_AUTO_AUTH.md` before touching the daemon.

- Know where the PIN lives and never write its value anywhere. The PIN is stored only in `~/.config/honor-auth/unlock-pin` (chmod 600) with an identical backup at `~/.config/honor-auth/unlock-pin.bak` (chmod 600), outside the repo. The launcher reads it at runtime and passes it only in memory. Never print it, never paste it into a file, a report, a commit, STATUS.md or memory, and never echo it in a command that lands in a log.

## Check the daemon

- Read the live state with `type C:\HonorAuth\status.json` on the ThinkPad. A healthy daemon shows `state` as `watching`, `cycles` increasing, `last_cycle` seconds old and `cycle_ms` between roughly 800 and 3500.

- Read the tail of `C:\HonorAuth\watcher.log` on the ThinkPad for the event stream. Each event is one of `PROMPT_DETECTED`, `TAP`, `CONFIRMED`, `TAP_FAILED`, `NUMBER_WAITING`, `UNLOCK_OK`, `UNLOCK_FAILED` or `UNLOCK_NO_PIN`. The log never contains the PIN, a challenge number or a TOTP code.

- Confirm the process with `tasklist /FI "IMAGENAME eq pythonw.exe"` on the ThinkPad. The daemon is the `pythonw.exe` in session Services (session 0). A `pythonw.exe` in a user session is not the daemon.

- Confirm the watchdog cron exists on this VM with `cron.list` and look for `honor-watchdog` running every 5 minutes. The watchdog log is `ops/honor-auth/watcher/watchdog.log` in the repo.

## Launch and stop the daemon

- Launch it with `bash ops/honor-auth/watcher/launch-daemon.sh` from the repo root on this VM. The launcher reads the PIN from the secure store at runtime and starts the daemon detached through WMI (`Win32_Process.Create`) so it survives closing SSH. Never launch it with `Start-Process` from an SSH session, since that process dies when SSH disconnects.

- Relaunch it after a code change with `bash ops/honor-auth/watcher/launch-daemon.sh --force`. Without `--force` the launcher exits quietly when the daemon is already alive.

- Stop it from the ThinkPad with `schtasks /end /tn HonorAuthWatcher` and then `taskkill /IM pythonw.exe /F`, but only when you have confirmed that PID is the watcher. Deleting `C:\HonorAuth\watcher.lock` releases the single-instance lock.

- Never run two instances at once. The lock file `C:\HonorAuth\watcher.lock` is stale after 180 seconds without a heartbeat, and a second instance exits on the lock.

## Unlock the phone by hand

- Use `ops/honor-auth/unlock/unlock.bat <PIN>` on the ThinkPad or `HONOR_PIN=<PIN> ops/honor-auth/unlock/unlock.sh` on a POSIX host. Pass the PIN only as an argument or an environment variable at run time.

- Expect the full lock to verified-unlocked cycle to take about 25 to 35 seconds, mostly SSH overhead to the ThinkPad, not ADB. The script wakes the phone, swipes up, types the PIN and verifies with `dumpsys trust` that `deviceLocked` is 0.

- Know that `input text` does not work in the PIN prompt the daemon uses. The daemon taps "USAR PIN" first and then sends the digits as keyevents plus ENTER. The standalone unlock script types with `input text` and falls back to one keyevent per digit when that fails. There are two PIN stages, the work-profile PIN first and then the device PIN.

- If a work-profile credential prompt ("Ingresa tu PIN de trabajo") or a Google prompt ("¿Estás intentando acceder?") intercepts the screen, dismiss it with Back (keyevent 4) and retry. Never tap a Google prompt by hand during a live login unless the login coordinator asked for it.

- Delete any `uiautomator` dump from the phone after a manual test with `rm /sdcard/window_dump.xml`, because the PIN field shows the typed digits in the dump.

## Relay the number for number-match

- Write the number only from the login side, never from the phone. Extract it from the login screen with `ops/accounts/number-match/extract_number.py` and copy it by `mesh scp` to `C:\HonorAuth\expected-number.txt` as one line with the two digits, a space and the expiry epoch, valid for 120 seconds.

- Keep only one number-match in flight at a time. The daemon consumes the file on the next cycle and deletes it after use. Without a relayed number the daemon logs `NUMBER_WAITING` and touches nothing, because the correct number lives on the login screen, not on the phone.

- Treat the number variant as synthetic until a real one is captured. No live number prompt has been seen yet, so validate the first live one end to end with the login campaign before trusting the path.

## Relay a TOTP code request

- Write a request only from the login side. Copy one line with the account substring, a space and the expiry epoch to `C:\HonorAuth\code-request.txt`. The daemon opens Authenticator if needed, reads the code for that account and leaves `C:\HonorAuth\code-answer.txt` with the code and its expiry epoch, valid for 60 seconds and deleted on expiry.

- Never read the code from the log. The code value never goes into `watcher.log` or any report. The consumer must type the code as soon as it reads it, since the reader guarantees at least 10 seconds of validity.

- Know that Google accounts have no TOTP in Authenticator on the main profile of this phone (measured: 3 rows, 2 AWS + 1 `ok`). Google logins use the Prompt, not a code. The reader now scrolls the list and also searches the Island work profile (`google-island`, `microsoft-island`), where many accounts live — the Island inventory is not measured yet, so a Google login asking for a 6-digit code is solvable from the phone if that account is enrolled in Authenticator in either profile. If it is enrolled in neither, the challenge must pivot (see the unified challenge system below).

- Read a code directly without the daemon with `honor_code_reader.py` from `ops/honor-auth/code-reader/`, which prints one JSON line on stdout. The live copy is in `C:\Users\Usuario\honor-tools\` on the ThinkPad. It needs `HONOR_PIN` in the environment of the command and takes about 11 seconds per cycle, up to about 25 seconds when it must unlock first.

## Unified challenge system

- One pipeline resolves every Google login challenge the same way: `ops/honor-auth/challenges/challenge_system.py` (registry of 10 challenge types, resolvers in order, fallback, append-only log `challenge_log.jsonl` with no codes, passwords or PIN). Full doc: `docs/CHALLENGE_SYSTEM.md`.
- Push ("Sí, soy yo") is tapped by the daemon; number-match is relayed from the login page (`extract_number.py` + `expected-number.txt`); TOTP goes through the daemon relay (reader with scroll + Island); SMS is read over ADB (`content query` on the inbox, then notification dump, then the Messages app); call and backup codes have no automatic reader and pivot to "Try another way"; recovery email needs the mail-service (`:20133`, currently down) and otherwise pivots; reCAPTCHA means cool down and retry.
- The login pipeline (`ops/accounts/login-pipeline.py`) is wired to it: it classifies the challenge, pivots up to twice for unresolvable ones, and calls the automatic resolver first for TOTP/SMS/number/push. Never ask Rubén for a code, a tap or any manual step — the phone has everything.
- When a new challenge variant appears, integrate it into the registry and the detector instead of improvising, and verify it live with a low-risk account before trusting it.

## Reconnect after the phone restarts or changes IP

- Get the new address from the phone screen or from the ThinkPad ARP table. The phone IP is DHCP and the ADB port changes after a restart, so the old `192.168.1.94:37901` is only today's value, never a constant.

- Reconnect with `adb connect <ip>:<puerto>` on the ThinkPad and verify with `adb devices`. If the phone asks to pair again, the user passes the 6-digit pairing code from the phone dialog at that moment and you run `adb pair <ip>:<puerto-de-emparejamiento> <codigo>` from the ThinkPad. Pairing codes are transient and are never stored.

- Know that `adb mdns services` returns an empty list in this setup, so mDNS cannot rediscover the port. ARP rediscovery covers the IP only, by the phone Wi-Fi MAC. A port change after a phone restart needs the port from the phone screen or a fresh pairing.

- If `adb connect` fails while the port is open, run `adb kill-server` on the ThinkPad and connect again before concluding anything. If a single command reports the device as not found, retry it once, since the ThinkPad ADB server drops the device transiently.

## The ADB link must never drop

- Rubén's order (2026-11-29 19:26 MST): the wireless ADB link to the Honor X8 must NEVER turn off. Three layers keep it up: (1) the daemon retries reconnection on its own (mDNS + ARP by MAC + port scan); (2) the keeper on the phone (MacroDroid, free) re-enables `adb_wifi_enabled=1` at boot and every 15 min once installed; (3) the watchdog `ops/honor-auth/adb_watchdog.py` (cron `honor-adb-watchdog`, every 5 min) watches `adb devices` + `status.json` and raises a board signal (front `honor-adb-keeper`) if the phone is down for more than 5 min. State lives in `ops/STATUS.md` (HONOR-ADB-WATCH section) and `ops/honor-auth/adb_watch_state.json`.

- The keeper grant runs from the VM-side watchdog (as Usuario via mux, where adb is proven): when MacroDroid appears installed, it runs `adb shell pm grant com.arlosoft.macrodroid android.permission.WRITE_SECURE_SETTINGS` and verifies `granted=true`. The ThinkPad scheduled task `HonorKeeperTrigger` (PowerShell as SYSTEM) is DISABLED — PowerShell as SYSTEM hangs at startup on this ThinkPad (last result 0x800704C8) and the task piled up. The trigger script `ops/honor-auth/keeper/keeper-trigger.ps1` itself works when run as Usuario (verified live) and is the fallback; do not re-enable the SYSTEM task without fixing that hang.

- The phone's ADB port changes after a restart (37901 → 37055 seen). The `device` field of `status.json` is the daemon's startup value and can go stale; the live endpoint is what `adb devices` shows.

- One manual step remains: install MacroDroid from the Play Store on the Honor X8, then create the macro once per `ops/honor-auth/keeper/macrodroid-macro-spec.json` (the `.macro` format is proprietary and cannot be hand-authored). After that everything is automatic: grant, heartbeat file, verification, and the attended flip-test.

## Known limits

- The first `CONFIRMED` by the daemon itself has not happened yet. A real yes/no prompt was confirmed by hand, and the daemon replicates the same path, but its own first confirmation is still pending on the next live prompt from the campaign.

- The daemon never touches "No, no permitir". After each tap it verifies with a fresh dump that the prompt is gone and logs `CONFIRMED`. If the prompt is still there it does not re-tap blindly.

- The daemon cannot wake a phone that is powered off. The phone battery was 5 percent and charging when the daemon was deployed, so watch that it does not power off.

- The ThinkPad C: drive was about 3.8 GiB free and falling when the daemon was deployed. If the ThinkPad runs out of disk the daemon, the logs and the ADB server all degrade together.

- After a ThinkPad restart the scheduled task `HonorAuthWatcher` starts the watcher without a PIN. It then serves prompts only while the phone is unlocked and logs `UNLOCK_NO_PIN` when it is locked. The watchdog restores the PIN within 5 minutes.

- Backup codes for Google are not reachable over ADB. Opening the backup-code page in the phone browser redirects to a password challenge with no live session, so generate backup codes from an already authenticated desktop Playwright session and store them per account in the vault instead.

## Available connectors

- [Mesh Access](~/workspace/custom-skills/mesh-access/SKILL.md) for reaching the ThinkPad over Tailscale SSH and SCP, which is the only path to the phone.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
