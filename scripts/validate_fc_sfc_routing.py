"""Check saved C100 copper against the approved placement, schematic and KiCad DRC."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from heapq import heappop, heappush
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "hardware/fc_sfc"
BOARD = DESIGN / "fc_sfc_dumper.kicad_pcb"
PLACEMENT = ROOT / "docs/studies/fc_sfc_full_placement.json"
LAYERS = (pcb.F_Cu, pcb.B_Cu)
PLANES = (pcb.In1_Cu, pcb.In2_Cu)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def point_mm(v):
    return pcb.ToMM(v.x), pcb.ToMM(v.y)


def position(item):
    return point_mm(item.GetPosition())


def check_prototyping(board, footprint):
    require(footprint.GetFPIDAsString() == "Dumper:Proto_30x4_P2.54_D0.8" and
            footprint.IsBoardOnly() and footprint.IsExcludedFromBOM() and
            footprint.IsExcludedFromPosFiles(), "Prototype footprint attributes changed")
    require(position(footprint) == (12, 90) and footprint.GetOrientationDegrees() == 0,
            "Prototype footprint moved")
    pads = {pad.GetNumber(): pad for pad in footprint.Pads()}
    require(set(pads) == {str(i) for i in range(1, 121)}, "Expected 120 independent pads")
    connections = board.GetConnectivity()
    for i in range(120):
        pad = pads[str(i + 1)]
        expected = (12 + (i % 30) * 2.54, 90 + (i // 30) * 2.54)
        require(math.dist(position(pad), expected) < 1e-6 and pad.GetNetCode() == 0 and
                pad.GetAttribute() == pcb.PAD_ATTRIB_PTH and
                pad.GetShape() == pcb.PAD_SHAPE_CIRCLE and
                point_mm(pad.GetSize()) == (1.8, 1.8) and
                point_mm(pad.GetDrillSize()) == (.8, .8),
                f"Prototype pad geometry or net differs at {i + 1}")
        require(all(pad.IsOnLayer(layer) for layer in LAYERS + PLANES + (pcb.F_Mask, pcb.B_Mask)),
                f"Prototype pad layer differs at {i + 1}")
        require(not any(item.m_Uuid != pad.m_Uuid for item in connections.GetConnectedItems(pad)),
                f"Prototype pad {i + 1} touches other copper")
        require(not any(connections.IsConnectedOnLayer(pad, layer) for layer in PLANES),
                f"Prototype pad {i + 1} touches a ground plane")


def check_pads(board):
    expected = {
        (node.get("ref"), node.get("pin")): net.get("name")
        for net in ET.parse(DESIGN / "reports/netlist.xml").findall("./nets/net")
        for node in net.findall("node")
    }
    locations = json.loads(PLACEMENT.read_text())["positions_mm"]
    # The 2 mm capacitor revision moves C3 from its ordered-board position.
    locations["C3"] = (92, 50)
    locations["C6"] = (26, 3)
    parts = {f.GetReference(): f for f in board.GetFootprints()}
    require("PROTO1" in parts, "Prototype area missing")
    check_prototyping(board, parts.pop("PROTO1"))
    require(parts.keys() == locations.keys(), "Footprint set changed")
    for ref, fp in parts.items():
        require(math.dist(position(fp), locations[ref]) < 1e-6, f"{ref} moved")

    pads = {}
    by_net = defaultdict(list)
    mounting_holes = []
    for ref, fp in parts.items():
        for pad in fp.Pads():
            if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
                require(point_mm(pad.GetDrillSize()) == (3.2, 3.2) and
                        position(pad) == position(fp), f"Unexpected NPTH at {ref}")
                mounting_holes.append(ref)
                continue
            key = ref, pad.GetNumber()
            require(key not in pads, f"Duplicate pad {key}")
            pads[key] = pad.GetNetname()
            by_net[pad.GetNetname()].append(pad)
    require(sorted(mounting_holes) == ["H1", "H2", "H3", "H4"], "Mounting holes differ")
    require(pads == expected, "Pad nets differ from schematic netlist")
    for ref in ("JP1", "JP2"):
        require(pads[ref, "1"] != pads[ref, "2"], f"{ref} is bridged")
    connections = board.GetConnectivity()
    for net, group in by_net.items():
        connected = {item.m_Uuid.AsString() for item in connections.GetConnectedItems(group[0])
                     if isinstance(item, pcb.PAD)}
        require(connected == {pad.m_Uuid.AsString() for pad in group}, f"Physical connectivity: {net}")
    return by_net


def check_planes(board):
    corners = [(0, 0), (100, 0), (100, 100), (0, 100)]
    expected_edges = {frozenset((a, b)) for a, b in zip(corners, corners[1:] + corners[:1])}
    edges = [shape for shape in board.GetDrawings() if shape.GetLayer() == pcb.Edge_Cuts]
    require(len(edges) == 4 and all(shape.GetShape() == pcb.SHAPE_T_SEGMENT for shape in edges)
            and {frozenset((point_mm(s.GetStart()), point_mm(s.GetEnd()))) for s in edges} == expected_edges
            and board.GetDesignSettings().GetBoardThickness() == pcb.FromMM(1.6), "Board outline or thickness changed")
    zones = [z for z in board.Zones() if not z.GetIsRuleArea()]
    require(board.GetCopperLayerCount() == 4 and len(zones) == 2 and
            {z.GetLayer() for z in zones} == set(PLANES), "Expected two inner ground planes")
    keepouts = [z for z in board.Zones() if z.GetIsRuleArea()]
    require(len(keepouts) == 4, "Missing mounting keepout")
    expected_squares = {
        frozenset((x + dx, y + dy) for dx in (-4, 4) for dy in (-4, 4))
        for x in (5, 95) for y in (5, 95)
    }
    actual_squares = {
        frozenset(point_mm(v) for v in z.Outline().Outline(0).CPoints()) for z in keepouts
    }
    require(actual_squares == expected_squares, "Mounting keepout dimensions or locations changed")
    for zone in keepouts:
        require(set(zone.GetLayerSet().Seq()) == set(LAYERS + PLANES) and
                zone.GetDoNotAllowTracks() and zone.GetDoNotAllowVias() and
                zone.GetDoNotAllowZoneFills(), "Mount keepout changed")

    areas = {}
    for zone in zones:
        layer = zone.GetLayer()
        require(zone.GetNetname() == "/GND" and zone.IsFilled() and
                zone.GetFilledPolysList(layer).OutlineCount() == 1,
                f"Plane missing or split on {board.GetLayerName(layer)}")
        require(zone.GetPadConnection() == pcb.ZONE_CONNECTION_THERMAL and
                zone.GetThermalReliefGap() == pcb.FromMM(.25) and
                zone.GetThermalReliefSpokeWidth() == pcb.FromMM(.30) and
                zone.GetIslandRemovalMode() == pcb.ISLAND_REMOVAL_MODE_ALWAYS,
                "Thermal or island settings changed")
        areas[board.GetLayerName(layer)] = round(zone.GetFilledArea() / 1e12, 2)
    return areas


def selected_paths(board, pads_by_net):
    """Measure centre-line distances on each layer; only plated holes can change layers."""
    pads = {f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}": p
            for group in pads_by_net.values() for p in group}
    examples = [
        ("U1.5V1", pin, .8) for pin in ("U1.5V3", "J1.27", "J1.58", "J3.30", "J3.31")
    ] + [
        ("J1.27", "C1.1", .5), ("J1.58", "C2.1", .5), ("C2.1", "C3.1", .5),
        ("J3.30", "C4.1", .5), ("J3.31", "C5.1", .5), ("J3.31", "C6.1", .5),
        ("U1.D5", "J3.32", .2), ("U1.D2", "J3.44", .2), ("U1.D3", "J3.14", .2),
        ("U1.D41", "J3.17", .2), ("U1.D40", "J3.47", .2),
        ("U1.D6", "J1.49", .2), ("U1.D9", "J1.23", .2),
    ]

    def xy(point):
        return point.x, point.y

    def graph(net, minimum):
        holes = {xy(p.GetPosition()) for p in pads_by_net[net] if p.GetAttribute() == pcb.PAD_ATTRIB_PTH}
        segments = []
        for item in board.GetTracks():
            if item.GetNetname() != net:
                continue
            if isinstance(item, pcb.PCB_VIA):
                holes.add(xy(item.GetPosition()))
            elif item.GetWidth() >= pcb.FromMM(minimum):
                segments.append((xy(item.GetStart()), xy(item.GetEnd()), item.GetLayer()))
        nodes = holes | {pt for a, b, _ in segments for pt in (a, b)}
        edges = defaultdict(list)
        for a, b, layer in segments:
            dx, dy = b[0] - a[0], b[1] - a[1]
            span = math.hypot(dx, dy)
            along = []
            # A T junction can land inside a long segment. Allow 1 nm for KiCad rounding.
            for x, y in nodes:
                rx, ry = x - a[0], y - a[1]
                dot = dx * rx + dy * ry
                if 0 <= dot <= dx * dx + dy * dy and abs(dx * ry - dy * rx) <= span:
                    along.append((dot, (x, y, layer)))
            along.sort()
            for (_, start), (_, end) in zip(along, along[1:]):
                length = math.dist(start[:2], end[:2]) / 1e6
                edges[start].append((end, length, 0))
                edges[end].append((start, length, 0))
        for x, y in holes:
            front, back = (x, y, pcb.F_Cu), (x, y, pcb.B_Cu)
            edges[front].append((back, 0, 1))
            edges[back].append((front, 0, 1))
        return edges

    def shortest(edges, start, end):
        pending = [(0, 0, (*start, layer)) for layer in LAYERS]
        visited = set()
        while pending:
            length, changes, node = heappop(pending)
            if node in visited:
                continue
            if node[:2] == end:
                return round(length, 3), changes
            visited.add(node)
            for target, span, transition in edges[node]:
                if target not in visited:
                    heappush(pending, (length + span, changes + transition, target))
        raise ValueError(f"No path at the selected width from {start} to {end}")

    graphs = {}
    measured = []
    for source, target, minimum in examples:
        a, b = pads[source], pads[target]
        key = a.GetNetname(), minimum
        require(b.GetNetname() == key[0], f"Net mismatch: {source} and {target}")
        if key not in graphs:
            graphs[key] = graph(*key)
        length, changes = shortest(graphs[key], xy(a.GetPosition()), xy(b.GetPosition()))
        measured.append({"net": key[0], "source": source, "target": target, "minimum_width_mm": minimum,
                         "path_mm": length, "layer_changes": changes})
    return measured


def measure_copper(board, by_net):
    by_layer, by_width, totals = Counter(), Counter(), Counter()
    power_lengths = Counter()
    vias, ground_vias, through_transitions = [], [], []
    connections = board.GetConnectivity()
    for track in board.GetTracks():
        net = track.GetNetname()
        require(net in by_net and not net.startswith("unconnected-"), f"Trace/via on {net}")
        if isinstance(track, pcb.PCB_VIA):
            require(track.GetViaType() == pcb.VIATYPE_THROUGH and
                    (track.TopLayer(), track.BottomLayer()) == LAYERS and
                    track.GetWidth(pcb.F_Cu) == pcb.FromMM(.6) and
                    track.GetDrillValue() == pcb.FromMM(.3), "Unexpected via geometry")
            if net == "/GND":
                ground_vias.append(track)
            else:
                require(all(connections.IsConnectedOnLayer(track, l) for l in LAYERS),
                        f"Via does not connect both outer layers: {net} {position(track)}")
                vias.append(track)
            continue
        layer = track.GetLayer()
        width = pcb.ToMM(track.GetWidth())
        require(layer in LAYERS, f"Trace on inner layer: {net}")
        require(width >= (.5 if net in ("/+5V", "/GND") else .2), f"Narrow trace on {net}")
        length = pcb.ToMM(track.GetLength())
        totals[net] += length
        by_layer[board.GetLayerName(layer)] += 1
        by_width[width] += 1
        if net == "/+5V":
            power_lengths[width] += length

    grounds = by_net["/GND"] + ground_vias
    for ground in grounds:
        require(all(connections.IsConnectedOnLayer(ground, layer) for layer in PLANES),
                f"GND does not connect to both planes at {position(ground)}")
    for net, pads in by_net.items():
        if net != "/GND":
            through_transitions.extend(pad for pad in pads if all(
                connections.IsConnectedOnLayer(pad, layer) for layer in LAYERS))
    ground_points = [position(item) for item in grounds]
    transitions = vias + through_transitions
    distances = [min(math.dist(position(item), g) for g in ground_points) for item in transitions]
    require(vias and by_layer.keys() == {"F.Cu", "B.Cu"}, "No two-sided signal routing")
    return {
        "track_segments_by_layer": dict(sorted(by_layer.items())),
        "track_segments_by_width_mm": dict(sorted(by_width.items())),
        "length_mm": round(sum(totals.values()), 2),
        "copper_length_mm_by_net_including_branches": {n: round(totals[n], 2) for n in sorted(totals)},
        "power_length_mm_by_width": {w: round(n, 2) for w, n in sorted(power_lengths.items())},
        "signal_or_power_vias": len(vias), "gnd_stitching_vias": len(ground_vias),
        "plated_pad_layer_transitions": len(through_transitions),
        "transitions_within_2p5mm_of_gnd": sum(d <= 2.5 for d in distances),
        "layer_transitions": len(transitions),
        "max_transition_to_gnd_mm": round(max(distances), 3),
        "furthest_transition_net": transitions[distances.index(max(distances))].GetNetname(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, default=BOARD)
    parser.add_argument("--drc", type=Path, default=DESIGN / "reports/routed_drc.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    drc = json.loads(args.drc.read_text())
    checks = {k: len(drc[k]) for k in ("violations", "unconnected_items", "schematic_parity")}
    require(not any(checks.values()), f"KiCad DRC: {checks}")
    board = pcb.LoadBoard(str(args.board.resolve()))
    board.BuildConnectivity()
    pads = check_pads(board)
    project = DESIGN / "fc_sfc_dumper.kicad_pro"
    design_rules = DESIGN / "fc_sfc_dumper.kicad_dru"
    report = {
        "board_sha256": sha256(args.board.read_bytes()).hexdigest(),
        "project_sha256": sha256(project.read_bytes()).hexdigest(),
        "design_rules_sha256": sha256(design_rules.read_bytes()).hexdigest(),
        "kicad_version": drc["kicad_version"],
        "footprints": len(list(board.GetFootprints())),
        "schematic_pads_checked": sum(map(len, pads.values())),
        "independent_prototyping_pads_checked": 120,
        "supply_pads_checked": len(pads["/+5V"]),
        "filled_ground_area_mm2": check_planes(board),
        "gnd_pads_on_both_planes": len(pads["/GND"]),
        **measure_copper(board, pads), "pad_to_pad_paths": selected_paths(board, pads), "drc": checks,
    }
    data = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
