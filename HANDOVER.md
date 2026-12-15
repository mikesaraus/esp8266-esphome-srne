# Handover — ESP8266 + ESPHome SRNE ML2440 monitor

A single page to pick this project up cold. Read top to bottom once, then keep
`docs/register-map.md` open while you work.

## 1. What this is

An **ESP8266** running **ESPHome** that reads an **SRNE ML2440** (12/24 V, 40 A
MPPT) solar charge controller over **Modbus RTU** and serves the readings on a
**local web UI** (and optionally Home Assistant). Monitoring only — no control.

## 2. Current status

- Config, docs and repo scaffolding are **written and committed** (`main`).
- **Not yet compiled or flashed** — ESPHome was not installed on the build
  machine, so the YAML has had only a structural check, not a real
  `esphome config` validation.
- **Not yet wired to hardware** — the ML2440 comms-port voltage level is still
  unconfirmed (see §5), so nothing has talked to the real controller.

So: the software side is drafted; the next person's job is **validate → wire →
flash → verify registers**.

## 3. Repo layout

| File | What it is |
|---|---|
| `srne-ml2440.yaml` | The ESPHome config — Modbus transport, sensors, web UI |
| `secrets.yaml.example` | Copy to `secrets.yaml` (git-ignored) and add WiFi creds |
| `docs/register-map.md` | SRNE ML2440 / Renogy Rover Modbus map + verify steps |
| `README.md` | End-user setup: wiring, flashing, usage |
| `.gitignore` | ignores `secrets.yaml`, `.esphome/`, `*.bin` |

## 4. Decisions already made (and why)

- **Software UART on D1/D2 (GPIO5 RX, GPIO4 TX).** Keeps the hardware UART free
  for USB logging and flashing. 9600 baud (Modbus speed) is well within
  software-serial limits. Hardware-UART alternative is noted in the README if
  reliability ever becomes an issue.
- **Board = `nodemcuv2`.** Change in the `esp8266:` block to match the actual
  board (e.g. `d1_mini`).
- **Register map = Renogy Rover / SRNE ML family.** The ML2440 belongs to this
  family. Addresses/scaling are **community-sourced, not official SRNE**, so
  they are treated as unverified until checked on the real unit.
- **Web UI via ESPHome `web_server` v3**, plus an optional `api:` block for Home
  Assistant (safe to delete if HA isn't used).
- **Slave address = 1** (SRNE default). Some units use 255 (`0xFF`) — override
  `modbus_address` if reads time out.

## 5. OPEN QUESTION — resolve before wiring

**Is the ML2440's RJ12 comms port RS232 or 3.3 V TTL?** This is unconfirmed and
it determines the wiring. Feeding RS232 voltages into an ESP8266 GPIO can
destroy the pin.

With the controller powered, measure its TX pin to GND:
- idles ~**+3.3/+5 V**, dips to 0 V → **TTL** → wire direct (ESP8266 is 3.3 V;
  never apply 5 V to a GPIO).
- idles **negative** (−5…−12 V) → **RS232** → insert a **MAX3232**.

## 6. Next steps (in order)

1. **Install ESPHome & validate the config.**
   ```sh
   pip3 install esphome        # or: brew install esphome
   cd esp8266-esphome-srne
   esphome config srne-ml2440.yaml      # catches YAML/schema errors
   ```
2. **Create secrets:** `cp secrets.yaml.example secrets.yaml` and fill in WiFi.
3. **Confirm the port level** (§5) and wire accordingly (RX↔TX crossed, common
   GND, MAX3232 only if RS232).
4. **Flash over USB:** `esphome run srne-ml2440.yaml` (OTA after the first time).
5. **Verify registers against reality.** Open the web UI (device IP, or the
   `SRNE ML2440 Setup` hotspot at `192.168.4.1`) and compare each value to the
   controller's own screen. Or probe directly:
   ```sh
   mbpoll -m rtu -a 1 -b 9600 -P none -t 4 -r 256 -c 10 /dev/ttyUSB0
   ```
   A **Modbus exception 2** means that register doesn't exist on this firmware —
   the map differs and you'll need to probe for the real addresses.
6. Tune scaling (esp. daily-energy `0x0113` units) and the `0x0120` charging-
   state labels once real data is flowing.

## 7. Known risks / gotchas

- **Register map may not match this exact firmware.** Rebrands and revisions
  shift addresses — exception 2 is the tell. Budget time for probing.
- **Daily-energy scaling (`0x0113`)** varies (Wh vs 0.001 kWh); verify before
  trusting totals.
- **`0x0103` temperature** packs two signed bytes (controller hi / battery lo);
  the YAML splits them with per-sensor lambdas — sanity-check the signs.
- **ESP8266 is single-UART and modest on RAM.** Fine for this one device. To add
  a second device (e.g. an inverter) or a nicer UI, move to an **ESP32**.
- **Writes (Modbus 0x06) change charge parameters.** This project only reads;
  don't add writes you don't fully understand.

## 8. Related context

- Shares the same workflow and macOS/arduino tooling habits as the sibling
  **BW16-SH110x** repo (WiFi tool on a different board), but the two are
  otherwise unrelated — different chip, different SDK, different purpose.
