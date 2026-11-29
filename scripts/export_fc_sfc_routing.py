"""Plot the saved C100 front, back, power distribution and first ground plane."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "hardware/fc_sfc/fc_sfc_dumper.kicad_pcb"
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
FRONT, BACK, INK = "#ae3539", "#326ba8", "#172c39"


def element(parent, tag, **attributes):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}", {k: str(v) for k, v in attributes.items()})


def label(parent, x, y, value, size=2.25, **attrs):
    item = element(parent, "text", x=x, y=y, **{"font-size": size, **attrs})
    item.text = value
    return item


def mm(point):
    return pcb.ToMM(point.x), pcb.ToMM(point.y)


def power_view(group, board):
    pads = sorted((f.GetReference(), a.GetNumber(), a) for f in board.GetFootprints() for a in f.Pads())
    for ref, number, pad in pads:
        x, y = mm(pad.GetPosition())
        radius = pcb.ToMM(pad.GetSize().x) / 2
        element(group, "circle", cx=x, cy=y, r=radius, fill="#e2e6e8")

    tracks = [t for t in board.GetTracks() if t.GetNetname() == "/+5V"]
    for layer, color in ((pcb.B_Cu, BACK), (pcb.F_Cu, FRONT)):
        for track in tracks:
            if isinstance(track, pcb.PCB_VIA) or track.GetLayer() != layer:
                continue
            x1, y1 = mm(track.GetStart())
            x2, y2 = mm(track.GetEnd())
            element(group, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
                    **{"stroke-width": pcb.ToMM(track.GetWidth()), "stroke-linecap": "round"})
    for via in (t for t in tracks if isinstance(t, pcb.PCB_VIA)):
        x, y = mm(via.GetPosition())
        element(group, "circle", cx=x, cy=y, r=pcb.ToMM(via.GetWidth(pcb.F_Cu)) / 2, fill=INK)
        element(group, "circle", cx=x, cy=y, r=pcb.ToMM(via.GetDrillValue()) / 2, fill="white")

    annotations = {
        "U1.5V1": (17, 83), "U1.5V3": (17, 88),
        "J1.27": (85, 36), "J1.58": (86, 26), "J3.30": (93, 20), "J3.31": (6, 15),
        "C1.1": (76, 51), "C2.1": (85, 51), "C3.1": (94, 51),
        "C4.1": (84, 2.3), "C5.1": (11, 2.3), "C6.1": (26, 2.3), "TP1.1": (68, 71),
    }
    for ref, number, pad in pads:
        if pad.GetNetname() != "/+5V":
            continue
        x, y = mm(pad.GetPosition())
        element(group, "circle", cx=x, cy=y, r=pcb.ToMM(pad.GetSize().x) / 2, fill=INK)
        element(group, "circle", cx=x, cy=y, r=pcb.ToMM(pad.GetDrillSize().x) / 2, fill="white")
        key = f"{ref}.{number}"
        if key in annotations:
            tx, ty = annotations[key]
            caption = key if ref in ("U1", "J1", "J3") else ref
            label(group, tx, ty, caption, 1.75, **{"text-anchor": "middle", "font-weight": 600,
                  "paint-order": "stroke", "stroke": "white", "stroke-width": ".55", "stroke-linejoin": "round"})


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--kicad-cli", default="kicad-cli")
    args.add_argument("--output", type=Path, default=ROOT / "hardware/layout/routed_c100.svg")
    options = args.parse_args()
    board = pcb.LoadBoard(str(BOARD))
    svg = ET.Element(f"{{{SVG}}}svg", {"viewBox": "0 0 220 249", "width": "1210", "height": "1369.5",
                      "font-family": "Hiragino Sans, Noto Sans CJK JP, sans-serif", "fill": INK})
    element(svg, "title").text = "FC／SFC兼用 C100 配線図"
    element(svg, "desc").text = "実装面から同じ向きで比較する表・裏の銅箔、5V経路、内層1のGND面。"
    element(svg, "rect", width=220, height=249, fill="white")
    label(svg, 6, 7.8, "FC／SFC兼用ダンパー　C100 配線図", 4.7, **{"font-weight": 650})
    label(svg, 6, 13.2, "100 × 100 mm  ／  4層  ／  全図とも部品面から見た向き", 2.55)
    with tempfile.TemporaryDirectory() as name:
        subprocess.run([options.kicad_cli, "pcb", "export", "svg", "--mode-multi",
                        "--layers", "F.Cu,B.Cu,In1.Cu", "--common-layers", "Edge.Cuts",
                        "--page-size-mode", "2", "--exclude-drawing-sheet", "--drill-shape-opt", "2",
                        "-o", name, str(BOARD)], check=True)
        panels = [
            (6, 23, "表面   F.Cu", "F_Cu"), (114, 23, "裏面   B.Cu", "B_Cu"),
            (6, 138, "+5V   両スロットへの給電経路", None),
            (114, 138, "内層   In1.Cu のGND面", "In1_Cu"),
        ]
        for x, y, title, layer in panels:
            label(svg, x, y - 2, title, 3.1, **{"font-weight": 600})
            group = element(svg, "g", transform=f"translate({x} {y})")
            element(group, "rect", width=100, height=100, fill="white")
            if layer:
                plot = ET.parse(Path(name) / f"{BOARD.stem}-{layer}.svg").getroot()
                for child in plot.findall(f"{{{SVG}}}g"):
                    group.append(child)
            else:
                power_view(group, board)
            element(group, "rect", width=100, height=100, fill="none", stroke="#788b93",
                    **{"stroke-width": ".17"})

    label(svg, 6, 127, "上段は各外層の実配線。穴とランドは両図で同じ座標に表示。", 2.1)
    label(svg, 6, 244, "赤 = 表　青 = 裏　　幹線 0.80 mm ／ 分岐 0.50 mm", 2.1)
    label(svg, 114, 244, "In1.Cu と In2.Cu はそれぞれ全面GND。四隅は固定具用の銅箔禁止領域。", 1.95)
    ET.indent(svg)
    data = ET.tostring(svg, encoding="unicode")
    options.output.write_text("\n".join(line.rstrip() for line in data.splitlines()) + "\n")


if __name__ == "__main__":
    main()
