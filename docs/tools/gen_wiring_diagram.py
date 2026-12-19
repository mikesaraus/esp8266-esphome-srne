#!/usr/bin/env python3
"""Generate docs/wiring-diagram.svg: realistic, to-scale wiring of
SRNE ML2440 RJ12 -> DB9 male breakout -> MAX3232 (DB9 female) -> NodeMCU V3 (CH340).

Usage (no dependencies, Python 3 standard library only):
    python3 docs/tools/gen_wiring_diagram.py            # writes docs/wiring-diagram.svg
    python3 docs/tools/gen_wiring_diagram.py out.svg    # writes somewhere else

Every part is drawn at S px per mm from its real dimensions, so edit sizes in
millimetres. Things you are most likely to change:
  - `hdr`  : the MAX3232 TTL header order (top -> bottom) printed on your module
  - `top` / `bot` : the NodeMCU header labels
  - the bottom-panel `cols` lists (hardware, tools, checklist)
"""
import sys
from pathlib import Path

S = 6.0                      # px per mm (all parts drawn to this scale)
W, H = 1200, 1120
out = []
def e(s): out.append(s)

AMBER, BLUE, BLACK, RED, GREY = "#d97706", "#2563eb", "#111827", "#dc2626", "#9ca3af"
GOLD = "#d4a017"

def text(x, y, s, cls="li", anchor="start", extra=""):
    e(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}" {extra}>{s}</text>')

e(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">
<title>Wiring: SRNE ML2440 RJ12 to DB9 breakout to MAX3232 (DB9) to NodeMCU V3 ESP8266</title>
<style>
 .h1{{font-size:24px;font-weight:700;fill:#111827}}
 .sub{{font-size:14px;fill:#4b5563}}
 .part{{font-size:15px;font-weight:700;fill:#111827}}
 .partsub{{font-size:12px;fill:#4b5563}}
 .silk{{font-size:7.5px;font-weight:700;fill:#f9fafb}}
 .silkd{{font-size:7.5px;font-weight:700;fill:#111827}}
 .lbl{{font-size:12.5px;font-weight:700}}
 .li{{font-size:13px;fill:#1f2937}}
 .lim{{font-size:12px;fill:#6b7280}}
 .warn{{font-size:12.5px;font-weight:700;fill:#b91c1c}}
 .sect{{font-size:16px;font-weight:700;fill:#111827}}
</style>
<rect width="{W}" height="{H}" fill="#ffffff"/>''')

# ---------------------------------------------------------------- title + scale
text(40, 44, "Wiring: SRNE ML2440 → DB9 breakout → MAX3232 → ESP8266", "h1")
text(40, 68, "Modbus RTU over RS232, 9600 8N1 · software UART on D1/D2 · matches srne-ml2440.yaml", "sub")
e(f'<line x1="1100" y1="52" x2="{1100+10*S}" y2="52" stroke="#111827" stroke-width="2"/>')
e(f'<line x1="1100" y1="47" x2="1100" y2="57" stroke="#111827" stroke-width="2"/><line x1="{1100+10*S}" y1="47" x2="{1100+10*S}" y2="57" stroke="#111827" stroke-width="2"/>')
text(1100 + 5*S, 42, "10 mm", "lim", "middle")
text(1160, 74, "parts drawn to scale", "lim", "end")

# ================================================================ RJ12 plug + cable
CY = 300                                  # common centre line of the top row
PX0, PL, PW = 70, 20*S, 9.65*S            # RJ12 plug: 9.65 mm wide, ~20 mm long
py0 = CY - PW/2
e(f'<rect x="{PX0}" y="{py0:.1f}" width="{PL:.1f}" height="{PW:.1f}" rx="5" fill="#e5e7eb" fill-opacity="0.85" stroke="#6b7280" stroke-width="1.5"/>')
for i in range(6):                         # 6 gold contacts, 1.02 mm pitch
    y = CY + (i - 2.5) * 1.02 * S
    e(f'<line x1="{PX0+4}" y1="{y:.1f}" x2="{PX0+4+4*S}" y2="{y:.1f}" stroke="{GOLD}" stroke-width="2.6"/>')
e(f'<rect x="{PX0+PL}" y="{CY-3.3*S:.1f}" width="{6*S}" height="{6.6*S:.1f}" fill="#d1d5db" stroke="#9ca3af"/>')  # flat cable
text(PX0 + PL/2, py0 - 12, "RJ12 6P6C plug", "lbl", "middle", 'fill="#111827"')
text(PX0 - 6, CY + 4, "◀", "lim", "end")
text(40, py0 + PW + 22, "to ML2440 COM port", "lim")

# fan-out of the 6 wires
FX0 = PX0 + PL + 6*S                     # end of jacket
wire_cols = {1: AMBER, 2: BLUE, 3: BLACK, 4: GREY, 5: RED, 6: RED}
fan_y = {i: CY - 62 + (i-1)*25 for i in range(1, 7)}
fan_end = {}
for i in range(1, 7):
    y0 = CY + (i - 3.5) * 1.0 * S
    y1 = fan_y[i]
    x1 = FX0 + 30
    dash = ' stroke-dasharray="5 3"' if i >= 5 else ''
    e(f'<path d="M{FX0} {y0:.1f} C{FX0+18} {y0:.1f} {x1-18} {y1:.1f} {x1} {y1:.1f}" fill="none" stroke="{wire_cols[i]}" stroke-width="3.2"{dash}/>')
    fan_end[i] = (x1, y1)
    text(x1 + (0 if i <= 3 else 2), y1 - 5, str(i), "lim", "start", 'font-weight="700"')
# pins 4,5,6: trimmed and taped
for i in (4, 5, 6):
    x1, y1 = fan_end[i]
    e(f'<rect x="{x1}" y="{y1-4}" width="16" height="8" rx="2" fill="#374151"/>')
text(40, py0 + PW + 52, "Wires 5 + 6 = Power +", "warn")
text(40, py0 + PW + 68, "DO NOT CONNECT: tape the ends", "warn")
text(40, py0 + PW + 88, "Wire 4 = spare GND: tape it", "lim")
text(40, py0 + PW + 104, "Pin numbers: identify with a meter (README)", "lim")

# ================================================================ DB9 male breakout
BX0, BY0, BW, BH = 350, CY - 25*S, 30*S, 50*S          # 30 x 50 mm green PCB
e(f'<rect x="{BX0}" y="{BY0}" width="{BW}" height="{BH}" rx="6" fill="#166534" stroke="#14532d" stroke-width="2"/>')
for (hx, hy) in ((BX0+10, BY0+10), (BX0+BW-10, BY0+10), (BX0+10, BY0+BH-10), (BX0+BW-10, BY0+BH-10)):
    e(f'<circle cx="{hx}" cy="{hy}" r="5" fill="#ffffff" stroke="#14532d"/>')
# screw-terminal block on the left edge: 9 positions, 5.0 mm pitch
TB = 8*S
e(f'<rect x="{BX0}" y="{BY0+2.5*S}" width="{TB}" height="{45*S}" fill="#15803d" stroke="#14532d"/>')
term_y = {}
for n in range(1, 10):
    ty = BY0 + (5 + (n-1)*5) * S
    term_y[n] = ty
    e(f'<circle cx="{BX0+TB/2+4}" cy="{ty}" r="9" fill="#d1d5db" stroke="#6b7280"/>')
    e(f'<line x1="{BX0+TB/2-2}" y1="{ty}" x2="{BX0+TB/2+10}" y2="{ty}" stroke="#4b5563" stroke-width="2"/>')
    e(f'<rect x="{BX0-3}" y="{ty-5}" width="7" height="10" fill="#0f3d1e"/>')       # wire entry
    used = n in (2, 3, 5)
    text(BX0 + TB + 8, ty + 4, str(n), "silk" if not used else "silk", "start",
         'font-size="11px"' + (' fill="#fde68a"' if used else ''))
# DB9 male (right-angle) on the right edge
DBH = 30.8*S
e(f'<rect x="{BX0+BW-10*S}" y="{CY-DBH/2:.1f}" width="{10*S}" height="{DBH:.1f}" fill="#9ca3af" stroke="#4b5563" stroke-width="1.5"/>')
e(f'<rect x="{BX0+BW}" y="{CY-8.5*S:.1f}" width="{6*S}" height="{17*S}" rx="3" fill="#cbd5e1" stroke="#4b5563" stroke-width="1.5"/>')
for dy in (-12.5*S, 12.5*S):
    e(f'<rect x="{BX0+BW}" y="{CY+dy-9:.1f}" width="12" height="18" rx="2" fill="#94a3b8" stroke="#475569"/>')
text(BX0+BW-5*S, CY + 4, "DB9", "silkd", "middle", 'font-size="10px" transform="rotate(-90 %.1f %d)"' % (BX0+BW-5*S, CY))
text(BX0 + BW/2, BY0 - 26, "DB9 male breakout", "part", "middle")
text(BX0 + BW/2, BY0 - 10, "screw terminals 1–9", "partsub", "middle")

# RJ12 wires -> terminals (1 -> 3, 2 -> 2, 3 -> 5)
for (rj, term, col) in ((1, 3, AMBER), (2, 2, BLUE), (3, 5, BLACK)):
    x0, y0 = fan_end[rj]
    ty = term_y[term]
    e(f'<path d="M{x0} {y0} C{x0+40} {y0} {BX0-45} {ty} {BX0+2} {ty}" fill="none" stroke="{col}" stroke-width="3.2"/>')

# ================================================================ "plugs in" arrow
GAP0, GAP1 = BX0 + BW + 6*S, 640 - 6*S
e(f'<line x1="{GAP0+6}" y1="{CY}" x2="{GAP1-6}" y2="{CY}" stroke="#6b7280" stroke-width="1.5" stroke-dasharray="4 3"/>')
e(f'<polygon points="{GAP1-6},{CY} {GAP1-14},{CY-5} {GAP1-14},{CY+5}" fill="#6b7280"/>')
text((GAP0+GAP1)/2, CY - 62, "plugs", "lim", "middle")
text((GAP0+GAP1)/2, CY - 48, "into", "lim", "middle")

# ================================================================ MAX3232 module (DB9 female)
MX0, MW, MH = 640, 34*S, 31*S
MY0 = CY - MH/2
e(f'<rect x="{MX0}" y="{MY0}" width="{MW}" height="{MH}" rx="6" fill="#1d4ed8" stroke="#1e3a8a" stroke-width="2"/>')
# DB9 female: flange at PCB edge, body on PCB, shell sticking out to the left
e(f'<rect x="{MX0}" y="{CY-DBH/2:.1f}" width="{10*S}" height="{DBH:.1f}" fill="#9ca3af" stroke="#4b5563" stroke-width="1.5"/>')
e(f'<rect x="{MX0-6*S}" y="{CY-8.2*S:.1f}" width="{6*S}" height="{16.4*S:.1f}" rx="3" fill="#cbd5e1" stroke="#4b5563" stroke-width="1.5"/>')
for dy in (-12.5*S, 12.5*S):
    e(f'<rect x="{MX0-12}" y="{CY+dy-9:.1f}" width="12" height="18" rx="2" fill="#94a3b8" stroke="#475569"/>')
text(MX0+5*S, CY + 4, "DB9", "silkd", "middle", 'font-size="10px" transform="rotate(-90 %.1f %d)"' % (MX0+5*S, CY))
# MAX3232 SOIC-16
cx, cy = MX0 + 19*S, CY
e(f'<rect x="{cx-30}" y="{cy-18}" width="60" height="36" rx="2" fill="#111827"/>')
for k in range(8):
    lx = cx - 26 + k*7.4
    e(f'<rect x="{lx:.1f}" y="{cy-23}" width="3" height="5" fill="#d1d5db"/><rect x="{lx:.1f}" y="{cy+18}" width="3" height="5" fill="#d1d5db"/>')
text(cx, cy + 4, "MAX3232", "silk", "middle", 'font-size="9px"')
# capacitors + LED
for (qx, qy) in ((cx-30, cy-52), (cx+10, cy-52), (cx-30, cy+38), (cx+10, cy+38)):
    e(f'<rect x="{qx}" y="{qy}" width="19" height="10" rx="1" fill="#a16207"/><rect x="{qx}" y="{qy}" width="4" height="10" fill="#d1d5db"/><rect x="{qx+15}" y="{qy}" width="4" height="10" fill="#d1d5db"/>')
e(f'<rect x="{MX0+MW-38}" y="{MY0+12}" width="10" height="6" fill="#ef4444"/>')
text(MX0+MW-33, MY0+28, "PWR", "silk", "middle")
# 4-pin TTL header on the right edge, 2.54 mm pitch.  Order drawn: GND, TXD, RXD, VCC (top -> bottom)
HX = MX0 + MW - 2*S
hdr = ["GND", "TXD", "RXD", "VCC"]
hdr_y = {}
e(f'<rect x="{HX-1.27*S:.1f}" y="{CY-2*2.54*S:.1f}" width="{2.54*S:.1f}" height="{4*2.54*S:.1f}" fill="#111827"/>')
for k, name in enumerate(hdr):
    y = CY + (k - 1.5) * 2.54 * S
    hdr_y[name] = y
    e(f'<rect x="{HX-2}" y="{y-2:.1f}" width="4" height="4" fill="{GOLD}"/>')
    text(HX - 12, y + 3, name, "silk", "end")
text(MX0 + MW/2, MY0 - 26, "MAX3232 module", "part", "middle")
text(MX0 + MW/2, MY0 - 10, "RS232 ↔ TTL, DB9 female", "partsub", "middle")

# ---- DB9 female front-view inset (enlarged)
IX, IY, IS = 470, 470, 9.0            # inset origin, px/mm (1.5x)
e(f'<rect x="{IX-20}" y="{IY-28}" width="270" height="170" rx="8" fill="#f9fafb" stroke="#e5e7eb"/>')
text(IX-6, IY-8, "MAX3232's DB9 socket, front view", "lbl", "start", 'fill="#111827"')
dx0 = IX + 115
top_w, bot_w, dh = 16.3*IS, 13.0*IS, 7.9*IS
y0d = IY + 18
e(f'<path d="M{dx0-top_w/2:.1f} {y0d} L{dx0+top_w/2:.1f} {y0d} L{dx0+bot_w/2:.1f} {y0d+dh:.1f} L{dx0-bot_w/2:.1f} {y0d+dh:.1f} Z" fill="#cbd5e1" stroke="#475569" stroke-width="2" stroke-linejoin="round"/>')
pinc = {2: BLUE, 3: AMBER, 5: BLACK}
for row, pins, n in ((0, [5, 4, 3, 2, 1], 5), (1, [9, 8, 7, 6], 4)):
    for j, p in enumerate(pins):
        px = dx0 + (j - (n-1)/2) * 2.77 * IS
        py = y0d + dh/2 + (row - 0.5) * 2.84 * IS
        col = pinc.get(p)
        e(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="10" fill="{col or "#ffffff"}" stroke="#334155" stroke-width="1.5"/>')
        text(px, py + 4, str(p), "silk" if col else "silkd", "middle", 'font-size="11px"')
e(f'<text x="{IX-6}" y="{IY+112}" class="lim"><tspan fill="{AMBER}">●</tspan> 3 = RS232 in   <tspan fill="{BLUE}">●</tspan> 2 = RS232 out   <tspan fill="{BLACK}">●</tspan> 5 = GND</text>')
text(IX-6, IY+128, "pin 1 is top right; numbers are moulded on it", "lim", "start")

# ================================================================ NodeMCU V3 (LoLin, CH340), antenna left
NX0, NY0, NL, NWd = 770, 590, 58*S, 31*S
e(f'<rect x="{NX0}" y="{NY0}" width="{NL}" height="{NWd}" rx="7" fill="#1f2937" stroke="#030712" stroke-width="2"/>')
for (hx, hy) in ((NX0+9, NY0+9), (NX0+NL-9, NY0+9), (NX0+9, NY0+NWd-9), (NX0+NL-9, NY0+NWd-9)):
    e(f'<circle cx="{hx}" cy="{hy}" r="5" fill="#ffffff" stroke="#030712"/>')
# ESP-12E: 24 x 16 mm, antenna area at the board's left end
ex0, ey0 = NX0 + 1*S, NY0 + NWd/2 - 8*S
e(f'<rect x="{ex0}" y="{ey0:.1f}" width="{24*S}" height="{16*S}" fill="#111827" stroke="#374151"/>')
zig = " ".join(f"{ex0+6+ (i%2)*22},{ey0+10+i*8:.1f}" for i in range(10))
e(f'<polyline points="{zig}" fill="none" stroke="{GOLD}" stroke-width="2"/>')
e(f'<rect x="{ex0+7*S}" y="{ey0+1.2*S:.1f}" width="{16*S}" height="{13.6*S:.1f}" rx="2" fill="#d1d5db" stroke="#6b7280"/>')
text(ex0+15*S, ey0+7*S, "ESP-12E", "silkd", "middle", 'font-size="11px"')
text(ex0+15*S, ey0+9.5*S, "ESP8266MOD", "silkd", "middle", 'font-size="8px"')
# CH340G, regulator, buttons, micro-USB
e(f'<rect x="{NX0+37*S}" y="{NY0+NWd/2-2*S:.1f}" width="{10*S}" height="{4*S}" fill="#111827" stroke="#4b5563"/>')
text(NX0+42*S, NY0+NWd/2+3, "CH340G", "silk", "middle")
e(f'<rect x="{NX0+29*S}" y="{NY0+NWd/2+5*S:.1f}" width="{6.5*S}" height="{3.5*S}" fill="#111827" stroke="#4b5563"/>')
for (bx, by, lab) in ((NX0+49*S, NY0+5.5*S, "RST"), (NX0+49*S, NY0+NWd-9*S, "FLASH")):
    e(f'<rect x="{bx}" y="{by}" width="{4.5*S}" height="{3.5*S}" fill="#e5e7eb" stroke="#6b7280"/><circle cx="{bx+2.25*S}" cy="{by+1.75*S}" r="5" fill="#111827"/>')
e(f'<rect x="{NX0+NL-4*S}" y="{NY0+NWd/2-3.8*S:.1f}" width="{5.6*S}" height="{7.6*S:.1f}" rx="2" fill="#cbd5e1" stroke="#475569" stroke-width="1.5"/>')
text(NX0 + 42*S, NY0 + NWd/2 - 4*S, "NodeMCU V3", "silk", "middle", 'font-size="9px"')
# headers: 15 pins each, 2.54 mm pitch, rows 27.94 mm apart
top = ["D0","D1","D2","D3","D4","3V","G","D5","D6","D7","D8","RX","TX","G","3V"]
bot = ["A0","G","VU","S3","S2","S1","SC","SO","SK","G","3V","EN","RST","G","VIN"]
ry_top = NY0 + 1.53*S
ry_bot = ry_top + 27.94*S
pin_x = lambda k: NX0 + (11 + k*2.54) * S
used = {1: AMBER, 2: BLUE, 5: RED, 6: BLACK}
for k in range(15):
    x = pin_x(k)
    for (ry, lab, dy) in ((ry_top, top[k], 15), (ry_bot, bot[k], -9)):
        e(f'<rect x="{x-6:.1f}" y="{ry-6:.1f}" width="12" height="12" fill="#030712"/><rect x="{x-2:.1f}" y="{ry-2:.1f}" width="4" height="4" fill="{GOLD}"/>')
        col = used.get(k) if ry == ry_top else None
        text(x, ry + dy, lab, "silk", "middle", f'fill="{col}" font-size="9px"' if col and col != BLACK else ('font-size="9px"' if col else ''))
text(NX0 + NL/2, NY0 + NWd + 26, "ESP8266 · NodeMCU V3 (CH340)", "part", "middle")
text(NX0 + NL/2, NY0 + NWd + 43, "micro-USB → Mac for flashing, or a 5 V USB adapter", "partsub", "middle")
# ring the used pins
for k, col in used.items():
    e(f'<circle cx="{pin_x(k):.1f}" cy="{ry_top:.1f}" r="9" fill="none" stroke="{col if col != BLACK else "#f9fafb"}" stroke-width="2"/>')

# ================================================================ TTL Dupont wires: header -> NodeMCU top row
ttl = [("TXD", 1, AMBER, 34), ("RXD", 2, BLUE, 52), ("VCC", 5, RED, 70), ("GND", 6, BLACK, 88)]
for name, k, col, off in ttl:
    y0 = hdr_y[name]
    x1, y1 = pin_x(k), ry_top
    e(f'<path d="M{HX} {y0:.1f} C{HX+off+30} {y0:.1f} {x1:.1f} {y1-150:.1f} {x1:.1f} {y1-8:.1f}" fill="none" stroke="{col}" stroke-width="3.2"/>')
    e(f'<rect x="{x1-5:.1f}" y="{y1-12:.1f}" width="10" height="10" fill="#111827" stroke="{col}" stroke-width="1.5"/>')
    e(f'<rect x="{HX-5}" y="{y0-5:.1f}" width="10" height="10" fill="#111827" stroke="{col if col != BLACK else "#f9fafb"}" stroke-width="1.5"/>')

# ESP pin callout box (to the right of the wires)
KX, KY = 985, 438
e(f'<rect x="{KX-12}" y="{KY-22}" width="{1188-KX}" height="118" rx="8" fill="#f9fafb" stroke="#e5e7eb"/>')
text(KX, KY - 4, "MAX3232 → ESP pin", "lbl", "start", 'fill="#111827"')
for i, (a, b, col) in enumerate((("TXD", "D1 (GPIO5)", AMBER), ("RXD", "D2 (GPIO4)", BLUE),
                                  ("VCC", "3V  (not VU/VIN)", RED), ("GND", "G", BLACK))):
    y = KY + 18 + i*21
    e(f'<line x1="{KX}" y1="{y-4}" x2="{KX+18}" y2="{y-4}" stroke="{col}" stroke-width="4"/>')
    text(KX + 26, y, f"{a} → {b}", "li")

text(MX0 + MW/2, MY0 + MH + 22, "Header order varies by module:", "lim", "middle")
text(MX0 + MW/2, MY0 + MH + 38, "match the printed labels, not the position", "lim", "middle")

# ================================================================ legend + notes (left, middle band)
LX, LY = 40, 650
text(LX, LY - 18, "Wire colours", "sect")
for i, (col, lab) in enumerate(((AMBER, "Data, controller → ESP"), (BLUE, "Data, ESP → controller"),
                                (BLACK, "Ground (common)"), (RED, "3.3 V power"))):
    y = LY + 8 + i*24
    e(f'<line x1="{LX}" y1="{y}" x2="{LX+30}" y2="{y}" stroke="{col}" stroke-width="4"/>')
    text(LX + 40, y + 4, lab, "li")
text(LX, LY + 116, "Diagram colours show function: real cable colours vary,", "lim")
text(LX, LY + 132, "so identify every wire with a multimeter first.", "lim")
text(LX, LY + 156, "No data? Swap DB9 terminals 2 ↔ 3, then D1 ↔ D2.", "lim")

# ================================================================ bottom panel
e(f'<line x1="40" y1="845" x2="1160" y2="845" stroke="#e5e7eb" stroke-width="2"/>')
cols = [
 (40, "Hardware", [
   ("☐ ESP8266: NodeMCU V3 (CH340)", "v2 or D1 mini also work"),
   ("☐ MAX3232 RS232↔TTL module, DB9 female", None),
   ("☐ DB9 male breakout, screw terminals", None),
   ("☐ RJ12 6P6C cable, all 6 wires", "not a landline cord (6P2C / 6P4C)"),
   ("☐ 4 female–female Dupont wires", None),
   ("☐ Micro-USB data cable (not charge-only)", None),
   ("☐ 5 V USB adapter (permanent install)", None),
 ]),
 (430, "Tools", [
   ("☐ Multimeter, DC volts (required)", None),
   ("☐ Wire stripper / flush cutters", None),
   ("☐ Small flat screwdriver (terminals)", None),
   ("☐ Electrical tape or heat-shrink", "for the pin 4 / 5 / 6 wires"),
   ("☐ RJ12 crimp tool + 6P6C plugs", "only if making your own cable"),
   ("☐ Mac with ESPHome", "pip3 install esphome"),
 ]),
 (820, "Before you power up", [
   ("1. Controller on, probe RJ12 wires vs GND:", "TX (pin 1) idles −5 to −9 V; 5 / 6 read + V"),
   ("2. ESP on USB, module wired, DB9 empty:", "the DB9 pin at −5 to −6 V vs pin 5 = RS232 out"),
   ("3. RS232 out → RJ12 pin 2, in → pin 1", None),
   ("4. VCC on 3V, never VU / VIN (5 V)", None),
   ("5. Grounds joined; nothing RS232 on the ESP", None),
 ]),
]
for (x, title, items) in cols:
    text(x, 878, title, "sect")
    y = 904
    for (a, b) in items:
        text(x, y, a, "li")
        if b:
            text(x + 18, y + 16, b, "lim"); y += 16
        y += 22

e('</svg>')
dest = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "wiring-diagram.svg"
dest.write_text("\n".join(out) + "\n")
print(f"wrote {dest}")
