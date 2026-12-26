#!/usr/bin/env python3
"""Draw header.svg and capture.svg for the profile page. Edit the values below, then run: python build.py"""
from html import escape
from pathlib import Path

NAME = ["UMAR", "NISAR"]
PROMPT = "umar@unaaa:~$ "
COMMAND = "carve disk.img --identity"
RESULT = ["1 identity recovered", "cybersecurity student / dfir + network security"]
SECRET = ("You opened the raw file. Good instinct. Every file leaves a trace and every packet tells a story. "
          "Flag: UNAAA{every_byte_leaves_a_trace} ")
SKILLS = [  # destination, type, info
    ("python", "CODE", "forensic tools and scripts"),
    ("bash", "CODE", "automation"),
    ("linux", "SYS", "command line and file systems"),
    ("kali", "SYS", "security toolkit"),
    ("wireshark", "NET", "packet analysis"),
    ("nmap", "NET", "network discovery"),
]

FG, SOFT, DIM, LINE, BG = "#3dff88", "#b4dcc3", "#7fae91", "#1d5a37", "#07100a"
TYPES = {"CODE": "#3dff88", "SYS": "#ffc857", "NET": "#5cc8ff"}
FONT = "ui-monospace,SFMono-Regular,Consolas,Menlo,'Liberation Mono',monospace"
GLYPHS = {
    "U": ["#...#"] * 6 + [".###."],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
}
WIDTH = 640


def svg(height, title, style, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" font-family="{FONT}">\n<title>{escape(title)}</title>\n'
            f"<style>{style}\n@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.scan{{opacity:0}}}}</style>\n"
            f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="8" fill="{BG}" stroke="{LINE}"/>\n{body}\n</svg>\n')


def header():
    cols, rows = 32, 17
    left, top, cell_w, cell_h = 58, 48, 17.7, 14
    data = (SECRET * (cols * rows // len(SECRET) + 1)).encode()[:cols * rows]

    lit = set()
    for line, word in enumerate(NAME):
        x = 1
        for letter in word:
            for y, bits in enumerate(GLYPHS[letter]):
                lit |= {(1 + line * 8 + y, x + i) for i, bit in enumerate(bits) if bit == "#"}
            x += len(GLYPHS[letter][0]) + 2

    typed, scan, step = 1.2, 1.4, 0.13
    done = scan + rows * step + 0.2
    char = 9  # width of one prompt character
    out = [f'<text x="16" y="30" font-size="15" fill="{FG}" textLength="{len(PROMPT.strip()) * char}">{escape(PROMPT.strip())}</text>']
    start = 16 + len(PROMPT) * char
    length = len(COMMAND) * char
    out.append(f'<text x="{start}" y="30" font-size="15" fill="{SOFT}" textLength="{length}">{escape(COMMAND)}</text>'
               f'<rect class="type" x="{start}" y="14" width="{length + 2}" height="22" fill="{BG}"/>')

    # The dim layer is a real hex dump: copy it out of this file and decode it.
    out.append(f'<g font-size="9.4" fill="#28683f">')
    for r in range(rows):
        y = top + r * cell_h + 10
        chunk = data[r * cols:(r + 1) * cols]
        out.append(f'<text x="16" y="{y}" fill="{DIM}" textLength="28">{r * cols:04x}</text>'
                   f'<text x="{left}" y="{y}" textLength="{cell_w * cols - 6:.0f}">{chunk.hex(" ")}</text>')
    out.append("</g>")

    out.append(f'<g font-size="9.4" fill="#0b7a3a" text-anchor="middle">')
    for r in range(rows):
        cells = sorted(c for row, c in lit if row == r)
        if not cells:
            continue
        y = top + r * cell_h
        boxes = "".join(f"M{left - 3.4 + c * cell_w:.1f} {y - .3:.1f}h17.9v14.4h-17.9z" for c in cells)
        text = "".join(f'<text x="{left + 5.4 + c * cell_w:.1f}" y="{y + 10}">{data[r * cols + c]:02x}</text>' for c in cells)
        out.append(f'<g class="row" style="animation-delay:{scan + r * step:.2f}s"><path d="{boxes}" fill="{FG}"/>{text}</g>')
    out.append("</g>")
    travel = rows * cell_h
    out.append(f'<rect class="scan" x="8" y="{top - 2}" width="{WIDTH - 16}" height="3" fill="{FG}"/>')

    y = top + travel + 26
    out.append(f'<g class="done"><text x="16" y="{y}" font-size="15" fill="{FG}">{escape(RESULT[0])}</text>'
               f'<text x="16" y="{y + 23}" font-size="15" fill="{SOFT}">{escape(RESULT[1])}</text></g>'
               f'<rect class="caret" x="{WIDTH - 28}" y="{y + 9}" width="9" height="17" fill="{FG}"/>')
    style = f"""
.type{{transform:translateX({length}px);animation:type {typed}s steps({len(COMMAND)}) both}}
.row{{animation:show .25s ease-out both}}
.scan{{opacity:0;animation:scan {rows * step:.2f}s linear {scan}s both}}
.done{{animation:show .4s ease-out {done:.2f}s both}}
.caret{{animation:blink 1.1s steps(2,jump-none) infinite}}
@keyframes type{{from{{transform:none}}}}
@keyframes show{{from{{opacity:0}}}}
@keyframes scan{{0%{{opacity:.9;transform:none}}96%{{opacity:.9}}100%{{opacity:0;transform:translateY({travel}px)}}}}
@keyframes blink{{to{{opacity:0}}}}"""
    return svg(y + 40, f"{' '.join(NAME).title()}, {RESULT[1]}", style, "\n".join(out))


def capture():
    columns = [("No.", 16), ("Time", 52), ("Source", 118), ("Destination", 182), ("Type", 296), ("Info", 350)]
    row_h, top = 27, 42
    out = [f'<path d="M1 9a8 8 0 0 1 8-8h{WIDTH - 18}a8 8 0 0 1 8 8v{top - 9}H1z" fill="#0c1c12"/><g font-size="14" fill="{DIM}">'
           + "".join(f'<text x="{x}" y="27">{name}</text>' for name, x in columns) + "</g>"]
    for i, (target, kind, info) in enumerate(SKILLS):
        y, color = top + i * row_h, TYPES[kind]
        values = [str(i + 1), f"{i * 0.137:.3f}", "umar", target, kind, info]
        cells = "".join(f'<text x="{x}" y="{y + 18}" fill="{color if name in ("Type", "Destination") else SOFT}">{escape(value)}</text>'
                        for value, (name, x) in zip(values, columns))
        out.append(f'<g class="row" font-size="14" style="animation-delay:{0.3 + i * 0.35:.2f}s">'
                   f'<rect x="1" y="{y}" width="{WIDTH - 2}" height="{row_h}" fill="{color}" fill-opacity=".07"/>{cells}</g>')
    y, last = top + len(SKILLS) * row_h, 0.3 + len(SKILLS) * 0.35
    out.append(f'<g class="row" style="animation-delay:{last:.2f}s"><text x="16" y="{y + 24}" font-size="14" fill="{DIM}">'
               f'{len(SKILLS)} packets captured, 0 dropped</text></g><rect class="caret" x="{WIDTH - 28}" y="{y + 11}" width="9" height="16" fill="{FG}"/>')
    style = """
.row{animation:show .3s ease-out both}
.caret{animation:blink 1.1s steps(2,jump-none) infinite}
@keyframes show{from{opacity:0;transform:translateY(5px)}}
@keyframes blink{to{opacity:0}}"""
    return svg(y + 38, "Tools: " + ", ".join(s[0] for s in SKILLS), style, "\n".join(out))


if __name__ == "__main__":
    here = Path(__file__).parent
    for name, draw in (("header.svg", header), ("capture.svg", capture)):
        (here / name).write_text(draw(), encoding="utf-8", newline="\n")
        print(name, (here / name).stat().st_size, "bytes")
