# SRNE ML2440 — Modbus register map

The **SRNE ML series** (ML2420 / ML2430 / **ML2440** / ML4860 …) uses the same
Modbus map as the **Renogy Rover** family. These notes are compiled from
community reverse-engineering, **not** an official SRNE document.

> ⚠️ **Verify before you trust.** Different firmware revisions and rebrands
> shift addresses and scaling. Read one register at a time and sanity-check the
> value against the controller's own display before wiring it into automations.

## Link settings

| Setting | Value |
|---|---|
| Physical | **RS232** on the RJ12 (6P6C) port, needs a MAX3232 for 3.3 V logic |
| Baud | 9600 |
| Framing | 8 data bits, no parity, 1 stop bit (8N1) |
| Slave address | `1` (default); some units `255` / `0xFF` |
| Read function | `0x03` (read holding registers) |
| Write function | `0x06` (write single register) |

### Port pinout (RJ12 6P6C)

From SRNE's ML2420/2430/2440 user manual:

| Pin | Signal |
|---|---|
| 1 | TX, controller transmits |
| 2 | RX, controller receives |
| 3 | GND (power / signal) |
| 4 | GND (power / signal) |
| 5 | Power + |
| 6 | Power + |

TX/RX are from the controller's side: its TX goes to your adapter's RX. Pins
5/6 carry power, not data. Leave them unconnected.

**Confirm on your unit before wiring:** with the controller powered, measure
each wire against pin 3. TX (pin 1) should idle **negative** (about −5 to −9 V),
which confirms RS232 levels. Pin order flips on many flat cords, so identify
wires by voltage, not colour. See the README for MAX3232 wiring.

## Real-time telemetry (function 0x03)

| Addr | Quantity | Type | Scale / unit |
|---|---|---|---|
| `0x0100` | Battery SOC | U16 | % |
| `0x0101` | Battery voltage | U16 | ×0.1 V |
| `0x0102` | Battery charge current | U16 | ×0.01 A |
| `0x0103` | Controller temp (hi byte), Battery temp (lo byte) | 2×S8 | °C (signed, split bytes) |
| `0x0104` | Load/streetlight voltage | U16 | ×0.1 V |
| `0x0105` | Load current | U16 | ×0.01 A |
| `0x0106` | Load power | U16 | W |
| `0x0107` | PV (solar) voltage | U16 | ×0.1 V |
| `0x0108` | PV (solar) current | U16 | ×0.01 A |
| `0x0109` | Charging power | U16 | W |

## Daily statistics (function 0x03)

| Addr | Quantity | Type | Scale / unit |
|---|---|---|---|
| `0x010B` | Battery min voltage today | U16 | ×0.1 V |
| `0x010C` | Battery max voltage today | U16 | ×0.1 V |
| `0x010D` | Max charge current today | U16 | ×0.01 A |
| `0x010E` | Max discharge current today | U16 | ×0.01 A |
| `0x010F` | Max charge power today | U16 | W |
| `0x0110` | Max discharge power today | U16 | W |
| `0x0111` | Charge amp-hours today | U16 | Ah |
| `0x0112` | Discharge amp-hours today | U16 | Ah |
| `0x0113` | Power generation today | U16 | Wh *(scaling varies — verify)* |
| `0x0114` | Power consumption today | U16 | Wh *(verify)* |

## Cumulative / historical (function 0x03)

| Addr | Quantity | Type |
|---|---|---|
| `0x0115` | Total operating days | U16 |
| `0x0116` | Total over-discharges | U16 |
| `0x0117` | Total full charges | U16 |
| `0x0118`–`0x0119` | Total charge amp-hours | U32 |
| `0x011A`–`0x011B` | Total discharge amp-hours | U32 |
| `0x011C`–`0x011D` | Cumulative power generation | U32 |
| `0x011E`–`0x011F` | Cumulative power consumption | U32 |

## Status (function 0x03)

**`0x0120`** — low byte = **charging state**:

| Value | State |
|---|---|
| 0 | Charging deactivated |
| 1 | Charging activated |
| 2 | MPPT charging |
| 3 | Equalizing |
| 4 | Boost |
| 5 | Float |
| 6 | Current limiting (over-power) |

**`0x0121`–`0x0122`** — fault & warning bitfield (U32). Bit meanings vary by
firmware; treat as diagnostic only until confirmed.

## Device info (function 0x03)

| Addr | Quantity |
|---|---|
| `0x000A` | Rated voltage (hi byte) & rated charge current (lo byte) |
| `0x000B` | Rated discharge current & product type |
| `0x000C`–`0x0013` | Product model (16 ASCII chars) |
| `0x0014`–`0x0015` | Software version |
| `0x0016`–`0x0017` | Hardware version |
| `0x0018`–`0x0019` | Serial number |

## Verifying a register quickly

With ESPHome running, watch the log/web UI while you compare against the
controller's own screen. Or probe one register with any Modbus master
(e.g. `mbpoll`):

```sh
# read 10 holding registers starting at 0x0100 (256), slave 1, 9600 8N1
mbpoll -m rtu -a 1 -b 9600 -P none -t 4 -r 256 -c 10 /dev/ttyUSB0
```

If a read returns **Modbus exception 2 (illegal data address)**, that register
doesn't exist on your firmware — the map differs and you'll need to probe for
the real addresses.

## Sources

- SRNE ML2420/ML2430/ML2440 user manual (port pinout, RS232):
  https://www.srnesolar.com/userfiles/files/2023/07/18/SR-ML24203040%20&%20ML2420-RS485_User%20Manual_V1.06.pdf
- Renogy Rover compatible reader listing ML2430/ML2440 over RS232 Modbus RTU:
  https://github.com/logreposit/renogy-rover-reader-service
