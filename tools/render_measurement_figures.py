"""Render public, schematic SVG figures from pinout_230.csv (Python 3 only)."""
from pathlib import Path
from collections import Counter
from html import escape
import csv

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"
with (ROOT / "pinout_230.csv").open(encoding="utf-8-sig", newline="") as stream:
    pins = list(csv.DictReader(stream))
assert len(pins) == 230 and {int(p["pin"]) for p in pins} == set(range(1, 231))
assert Counter(p["class"] for p in pins) == {
    "GND": 82, "A": 68, "B": 68, "E": 4, "A_prime": 2,
    "D": 2, "A_iso": 2, "C": 2,
}
COLORS = {
    "GND": "#94a3b8", "A": "#2563eb", "B": "#0f766e",
    "A_prime": "#b45309", "A_iso": "#087e9b", "C": "#c05621",
    "D": "#c0263d", "E": "#7c3aed",
}
NAMES = {"A_prime": "A′", "A_iso": "A_iso"}

def label(x, y, value, size=14, fill="#243449", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

def rect(x, y, w, h, fill, radius=2, stroke="none"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}"/>')

def line(x1, y1, x2, y2, color="#cbd5e1"):
    return f'<path d="M{x1} {y1} H{x2}" stroke="{color}" fill="none"/>' if y1 == y2 else f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" fill="none"/>'

def save(name, width, height, title, desc, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
           f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>'
           '<g font-family="Arial, Helvetica, sans-serif">'
           + rect(0, 0, width, height, "#f8fafc", 10)
           + "".join(body) + '</g></svg>\n')
    (OUT / name).write_text(svg, encoding="utf-8")

OUT.mkdir(parents=True, exist_ok=True)
b = [label(25, 34, "MI50 xGMI · 230 edge contacts", 24, weight=700),
     label(25, 58, "Power-off electrical classes · schematic projection, not a fabrication drawing", 14)]
# A common index axis is used for both faces. No physical scale is implied.
step, x0, gap = 8.1, 98, 29
def xpos(p):
    n = int(p["pos_index"])
    return round(x0 + (n - 1) * step + (75 * step + gap if p["segment"] == "Short" else 0)
                 + (step / 2 if p["side"] == "Back" else 0), 2)

long_end = x0 + 74 * step + step / 2
short_start = x0 + 75 * step + gap
b += [label((x0 + long_end) / 2, 90, "Long bank · 75 positions per face", 14, weight=700, anchor="middle"),
      label(short_start + 39 * step / 2, 90, "Short bank · 40 per face", 14, weight=700, anchor="middle"),
      line(x0, 99, long_end, 99), line(short_start, 99, short_start + 39 * step + step / 2, 99),
      label(22, 130, "Front", 14, weight=700), label(22, 169, "Back", 14, weight=700)]
for p in pins:
    x = xpos(p)
    y = 109 if p["side"] == "Front" else 148
    b.append(rect(x, y, 5.6, 25, COLORS[p["class"]], 1))
for index, text in [(1, "k=1"), (12, "k=12"), (75, "k=75")]:
    x = x0 + (index - 1) * step
    b.append(label(round(x + 2, 1), 194, text, 10, anchor="middle"))
for index, text in [(1, "m=1"), (40, "m=40")]:
    x = short_start + (index - 1) * step
    b.append(label(round(x + 2, 1), 194, text, 10, anchor="middle"))
b += [label(x0 + 5.5 * step, 215, "Sideband / isolation zone", 12, "#7c3aed", 700, "middle"),
      label(25, 242, "82 GND · 136 main-array contacts · 12 other contacts", 15, weight=700),
      label(25, 264, "Odd pins = front; even pins = back projected onto the same index axis. Spacing is illustrative.", 13)]
for x, cls, name in [(25,"GND","GND"), (110,"A","A · front array"), (265,"B","B · back array"),
                     (420,"A_prime","A′"), (488,"A_iso","A_iso"), (585,"C","C"),
                     (650,"D","D · OL"), (745,"E","E")]:
    b += [rect(x, 283, 14, 14, COLORS[cls]), label(x+20, 295, name, 13)]
b.append(label(25, 324, "Pairing, lane order, polarity and coupling topology remain under investigation.", 13, "#475569"))
save("mi50-230p-overview.svg", 1090, 342, "MI50 230-contact overview",
     "Electrical classes from the public pinout CSV. Schematic projection, not a dimensional drawing.", b)

b = [label(25, 34, "MI50 xGMI · sideband and isolation zone", 24, weight=700),
     label(25, 58, "Pins 1–24 · diode mode Fwd / Rev in V · signal functions unverified", 14)]
lookup = {int(p["pin"]): p for p in pins}
for k in range(1, 13):
    x = 77 + (k-1)*78
    b.append(label(x+33, 92, f"k={k}", 13, weight=700, anchor="middle"))
    for row, number in enumerate((2*k-1, 2*k)):
        p = lookup[number]
        y = 105 + row*100
        cls = NAMES.get(p["class"], p["class"])
        b += [rect(x, y, 68, 88, "#ffffff", 5, "#cbd5e1"),
              rect(x, y, 68, 5, COLORS[p["class"]], 2),
              label(x+34, y+23, f"Pin {number}", 13, weight=700, anchor="middle"),
              label(x+34, y+42, cls, 13, "#475569" if p["class"] == "GND" else COLORS[p["class"]], 700, "middle"),
              label(x+34, y+60, p["diode_fwd_V"], 12, anchor="middle"),
              label(x+34, y+76, p["diode_rev_V"], 12, anchor="middle")]
b += [label(16, 150, "Front", 12, weight=700), label(22, 250, "Back", 12, weight=700),
      label(25, 327, "Rows use a common index, with physical stagger omitted. OL = meter out of range.", 13),
      label(25, 348, "Classes describe observations; the functions of these contacts are unverified.", 13, "#475569")]
save("mi50-sideband-detail.svg", 1030, 368, "MI50 sideband measurements",
     "Per-contact diode readings for pins 1 through 24, from the public pinout CSV.", b)

b = [label(25, 34, "MI50 xGMI · main-array measurement comparison", 23, weight=700),
     label(25, 58, "Representative power-off readings; values do not establish TX/RX or coupling topology.", 14)]
for x, cls, title, volts, resist in [
    (25, "A", "Class A · front", "Fwd 0.397–0.402 V / Rev 0.854–0.855 V", "Representative intra-pair: 1.54–1.56 kΩ"),
    (520, "B", "Class B · back", "Fwd 0.271–0.277 V / Rev 0.277–0.279 V", "Representative to GND: ~2.07 kΩ")]:
    b += [rect(x, 80, 480, 175, "#ffffff", 8, "#cbd5e1"),
          rect(x, 80, 480, 5, COLORS[cls]),
          label(x+16, 109, title, 17, COLORS[cls], 700)]
    for j, name in enumerate(("GND", "SIG_A", "SIG_B", "GND")):
        bx = x + 16 + j*91
        b += [rect(bx, 122, 81, 27, COLORS[cls] if j in (1,2) else COLORS["GND"], 4),
              label(bx+40.5, 141, name, 12, "#ffffff" if j in (1,2) else "#172033", 700, "middle")]
    b += [label(x+16, 177, volts, 14), label(x+16, 201, resist, 14),
          label(x+16, 230, "Illustrative G-S-S-G grouping", 12, "#475569")]
b.append(label(25, 285, "A shared bias network and cross-face mating are hypotheses; bridge continuity is unverified.", 13, "#475569"))
save("mi50-array-comparison.svg", 1030, 306, "Class A and B measurement comparison",
     "Representative diode and resistance observations; topology remains unverified.", b)
