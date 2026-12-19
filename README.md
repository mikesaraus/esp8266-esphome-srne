# ESP8266 + ESPHome — SRNE ML2440 solar monitor

Read live data from an **SRNE ML2440** (12/24 V, 40 A MPPT) solar charge
controller with an **ESP8266** running **ESPHome**, over **Modbus RTU**. The ESP
hosts its own web UI and (optionally) feeds **Home Assistant**.

> ⚠️ The Modbus register map (SRNE ML / Renogy Rover family) is
> community-sourced. **Verify every register against your unit** before relying
> on it — see [`docs/register-map.md`](docs/register-map.md).

## Status

The firmware is flashed and running (WiFi, web UI and OTA work), but it has
**not yet been connected to a real ML2440**, so no register has been checked
against real data. Treat the first hookup as a bring-up: identify the cable's
wires (see [Identify the wires first](#identify-the-wires-first--do-not-skip-this)),
then check each reading against the controller's own screen (see
[Verifying the readings](#verifying-the-readings)).

## What you get

- Battery SOC / voltage / current, PV voltage / current / power, load, temps,
  charging state, daily generation.
- A **local web UI** at `http://<device-ip>/` — no Home Assistant required.
- Optional Home Assistant integration (richer graphs & history).

## Hardware

![Wiring diagram, parts drawn to scale: SRNE ML2440 RJ12 cable to DB9 male breakout, plugged into a DB9 MAX3232 module, Dupont wires to NodeMCU V3 pins D1, D2, 3V and G; with parts, tools and pre-power checklist](docs/wiring-diagram.svg)

| Item | Notes |
|---|---|
| ESP8266 board | NodeMCU V3 (LoLin, CH340 USB chip), as drawn. NodeMCU v2 or Wemos D1 mini also work. The config's `nodemcuv2` board setting suits both NodeMCU versions. |
| SRNE ML2440 | **RS232** comms port, RJ12 (6P6C) jack |
| RS232 converter | **MAX3232** "RS232 to TTL" module with a **DB9 female** socket and a 4-pin TTL header (VCC, GND, TXD, RXD) |
| DB9 male breakout | Screw-terminal adapter that plugs into the MAX3232's DB9 socket, so the RJ12 wires need no soldering |
| Cable | **RJ12 6P6C** (all 6 wires), not a landline cord |
| Jumper wires | 4 female-to-female Dupont wires (MAX3232 header to ESP) |
| USB cable | Micro-USB **data** cable (charge-only cables won't flash) |
| Power supply | 5 V USB adapter for a permanent install |
| Enclosure | Optional |

The diagram draws every part to scale (6 px = 1 mm). Module layouts differ
between sellers, so always go by the labels printed on your boards, not by
where a pin sits in the picture.

### Tools

| Tool | Needed for |
|---|---|
| **Multimeter** (DC volts) | **Required.** Identifying the RJ12 wires before connecting anything |
| Wire stripper / flush cutters | Preparing the cable ends |
| Small flat screwdriver | Screw terminals on the DB9 breakout |
| Heat-shrink or electrical tape | Insulating the unused wires (pin 4, and the power pins 5/6) |
| RJ12 crimp tool + 6P6C plugs | Only if you make your own cable |
| Mac with ESPHome | Flashing (see [Flashing](#flashing-from-macos)) |

### The SRNE comms port (RS232)

The ML2440's comms port is **RS232**, per SRNE's ML2420/2430/2440 manual. Its
voltages swing negative, which destroys an ESP8266 GPIO if wired direct, so a
**MAX3232 is required**.

| RJ12 pin | Signal |
|---|---|
| 1 | **TX**, data out of the controller |
| 2 | **RX**, data into the controller |
| 3, 4 | **GND** |
| 5, 6 | **Power +**. Never connect these to the ESP or MAX3232. |

> **Phone cords won't work.** Landline cords (e.g. PLDT) use the same plug but
> are usually 6P2C or 6P4C: they only carry the middle pins (3/4, ground here)
> and leave out pins 1 and 2. Count the gold contacts in the plug; you need 6.
> Also, flat cords with a plug on each end are usually reversed (pin 1 ↔ pin 6
> at the far end), so don't trust the colours. Identify the wires as below.

### Identify the wires first — do not skip this

Pin numbering depends on which way you hold the plug, and cords may be reversed,
so check each wire with a multimeter before wiring. Power the controller and
measure each wire against GND (pin 3):

- **TX (pin 1)** idles **negative**, about −5 to −9 V. This confirms RS232.
- **Pins 5/6** read a steady **positive** voltage. Label them and leave them free.
- **GND (pins 3/4)** read 0 V against each other.

### Wiring (software UART, default)

See the [wiring diagram](docs/wiring-diagram.svg) above. Wire by wire:

| From | To | Signal |
|---|---|---|
| RJ12 pin 1 (TX) | DB9 breakout terminal **3** (MAX3232 RS232 in) | Data, controller → ESP |
| RJ12 pin 2 (RX) | DB9 breakout terminal **2** (MAX3232 RS232 out) | Data, ESP → controller |
| RJ12 pin 3 (GND) | DB9 breakout terminal **5** | Ground |
| RJ12 pin 4 (GND) | nothing | Spare ground: tape it |
| RJ12 pins 5, 6 | nothing | Power +: tape, **never connect** |
| DB9 breakout | MAX3232 DB9 socket | Plugs straight in |
| MAX3232 **TXD** | ESP **D1 / GPIO5** (RX) | Data, controller → ESP |
| MAX3232 **RXD** | ESP **D2 / GPIO4** (TX) | Data, ESP → controller |
| MAX3232 GND | ESP **G** | Ground |
| MAX3232 VCC | ESP **3V** | Power (3.3 V, **not** VU/VIN, which are 5 V) |

On these modules the TTL labels name the module's own pins: **TXD** is the
module's output, so it goes to the ESP's RX. On a NodeMCU, D1, D2, 3V and G sit
next to each other on the same header row (the top row in the diagram).

#### Check DB9 pins 2 and 3 before connecting the controller

Most DB9 MAX3232 modules transmit on pin 2 and receive on pin 3, but not all.
Measure it once:

1. Wire the MAX3232 to the ESP (4 Dupont wires) and plug the ESP into USB.
2. Leave the DB9 empty. Set the multimeter to DC volts, black probe on DB9
   **pin 5**.
3. The pin that reads about **−5 to −6 V** is the module's **RS232 out**: it
   goes to RJ12 pin 2. The pin reading about **0 V** is **RS232 in**: it goes
   to RJ12 pin 1.

Power the MAX3232 from the ESP's **3V** pin, not 5 V, so its TTL outputs stay
at 3.3 V (safe for the ESP). The ESP itself stays on USB power. If no data
arrives, swap DB9 terminals 2 and 3, then try swapping the D1/D2 wires.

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
| `docs/wiring-diagram.svg` | Wiring diagram with parts, tools and pre-power checklist |
| `docs/tools/gen_wiring_diagram.py` | Regenerates the wiring diagram (`python3 docs/tools/gen_wiring_diagram.py`) |

## Known limitations

- **One device only.** The ESP8266 has a single hardware UART and limited RAM.
  To also read a second device (e.g. an inverter) or run a richer UI, move to
  an **ESP32**.
- **Read-only.** No Modbus writes are implemented.

## Safety & scope

For monitoring your **own** solar equipment. Writing registers (function `0x06`)
can change charge parameters — don't write values you don't understand.
