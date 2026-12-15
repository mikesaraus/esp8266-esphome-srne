# ESP8266 + ESPHome — SRNE ML2440 solar monitor

Read live data from an **SRNE ML2440** (12/24 V, 40 A MPPT) solar charge
controller with an **ESP8266** running **ESPHome**, over **Modbus RTU**. The ESP
hosts its own web UI and (optionally) feeds **Home Assistant**.

> ⚠️ The Modbus register map (SRNE ML / Renogy Rover family) is
> community-sourced. **Verify every register against your unit** before relying
> on it — see [`docs/register-map.md`](docs/register-map.md).

## Status

The config passes `esphome config` and compiles, but it has **not yet been
flashed or tested against a real ML2440**. Treat the first run as a bring-up:
confirm the port level, then check each reading against the controller's own
screen (see [Verifying the readings](#verifying-the-readings)).

## What you get

- Battery SOC / voltage / current, PV voltage / current / power, load, temps,
  charging state, daily generation.
- A **local web UI** at `http://<device-ip>/` — no Home Assistant required.
- Optional Home Assistant integration (richer graphs & history).

## Hardware

| Item | Notes |
|---|---|
| ESP8266 board | NodeMCU v2 or Wemos D1 mini (default config targets `nodemcuv2`) |
| SRNE ML2440 | RJ12 (6P6C) comms port |
| Level shifter | **MAX3232** *if* the port is RS232 level; nothing if it's 3.3 V TTL |
| Jumper wires | 3 signals: ESP TX → ctrl RX, ctrl TX → ESP RX, common GND |

### ⚠️ Check the port level first — do not skip this

The ML2440's RJ12 port may be **RS232** or **TTL**. Wiring RS232 voltages
straight into an ESP8266 GPIO can destroy the pin. With the controller powered,
measure its TX pin to GND:

- **Idles ~+3.3/+5 V, dips to 0 V** → TTL → wire direct (ESP8266 is **3.3 V**;
  never apply 5 V to a GPIO).
- **Idles negative (−5…−12 V)** → RS232 → put a **MAX3232** in between.

### Wiring (software UART, default)

| SRNE ML2440 | → | ESP8266 (NodeMCU/D1 mini) |
|---|---|---|
| Comms **RX** | ← | **D2 / GPIO4** (ESP TX) |
| Comms **TX** | → | **D1 / GPIO5** (ESP RX) |
| **GND** | — | **GND** (common) |

The config uses a **software UART** on D1/D2 so the hardware UART stays free for
USB logging and flashing. 9600 baud is well within software-serial limits.

> Prefer the hardware UART (more robust)? Move Modbus to `GPIO1`/`GPIO3`, and
> set `logger: baud_rate: 0` so it doesn't fight the serial port. You then read
> logs over the web UI / Home Assistant / OTA instead of USB.

## Flashing (from macOS)

1. Install ESPHome (once):
   ```sh
   pip3 install esphome        # or: brew install esphome
   ```
2. Create your secrets file:
   ```sh
   cp secrets.yaml.example secrets.yaml
   # edit secrets.yaml with your WiFi details
   ```
3. Validate the config (catches YAML/schema errors before you flash):
   ```sh
   esphome config srne-ml2440.yaml
   ```
4. Plug the ESP8266 in via USB and flash:
   ```sh
   esphome run srne-ml2440.yaml
   ```
   Pick the USB port when prompted. After the first flash you can update
   wirelessly (OTA) over WiFi.

## Using it

- **Web UI:** find the device IP (serial log, your router, or the
  `${friendly_name} Setup` hotspot at `192.168.4.1`), then open
  `http://<device-ip>/`. Every sensor updates live.
- **Home Assistant:** the device is auto-discovered via the `api:` block. Remove
  that block from the YAML if you don't use HA.

## Verifying the readings

Open the web UI and compare each value with the controller's own display. To
probe a register directly, see the `mbpoll` example in
[`docs/register-map.md`](docs/register-map.md#verifying-a-register-quickly). A
**Modbus exception 2** means the register doesn't exist on your firmware, so
the map differs and you'll need to probe for the real addresses.

Then tune the values most likely to be wrong:

- **Generation Today (`0x0113`)**: the unit may be Wh or 0.001 kWh, depending on firmware.
- **Temperatures (`0x0103`)**: one register holds two signed bytes (controller
  high, battery low). Check that below-zero readings come out negative.
- **Charging State (`0x0120`)**: check the labels against what the controller shows.

## Customising

- Change the board in the `esp8266:` section to match yours.
- Slave address: default `1`; set `modbus_address` to `0xFF` if your unit uses
  255.
- Add/adjust sensors using the full map in
  [`docs/register-map.md`](docs/register-map.md).

## Files

| File | Purpose |
|---|---|
| `srne-ml2440.yaml` | ESPHome config (sensors, Modbus, web UI) |
| `secrets.yaml.example` | Template for WiFi credentials (copy to `secrets.yaml`) |
| `docs/register-map.md` | SRNE ML2440 / Renogy Rover Modbus register reference |

## Known limitations

- **One device only.** The ESP8266 has a single hardware UART and limited RAM.
  To also read a second device (e.g. an inverter) or run a richer UI, move to
  an **ESP32**.
- **Read-only.** No Modbus writes are implemented.

## Safety & scope

For monitoring your **own** solar equipment. Writing registers (function `0x06`)
can change charge parameters — don't write values you don't understand.
