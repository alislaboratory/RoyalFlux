"""Generate the NFC poker chip board (39 mm round, 1.6 mm, 2-layer, green mask / ENIG / white silk).

Art (both faces): 6 edge spots, inner gold ring, dashed silk ring, 4 gold suits, denomination.
NFC version changes vs. the passive chip:
  * the edge spots sit over the coil band, so they are white silkscreen (no copper, no mask opening);
  * the inner gold ring is a sector with a small gap on each face (no closed copper loop);
  * the coil (AE1, net-tie footprint, B.Cu spiral) and the tag IC U1 + DNP tuning cap C1 on the bottom, centre;
    the bottom denomination is smaller and moved down to leave a clear area for the parts.

The parts are linked to poker-chip.kicad_sch (symbol UUIDs are read from it), so DRC schematic parity works.
This script is only for (re)creating the board from scratch. Once the board is a live KiCad project
(parts placed, tracks routed), edit it with KiCad / kicad_edit instead of regenerating.

Usage: python3 make_poker_chip.py OUT.kicad_pcb [DENOMINATION]
Also writes lib/poker-chip.pretty/<coil footprint>.kicad_mod (front-side library copy of the coil).
"""
import math, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
def _kicad_fp_dir():
    """KiCad's stock footprint libraries: $KICAD_FP_DIR, a KiCad env var, or the usual install paths."""
    for var in ("KICAD_FP_DIR", "KICAD10_FOOTPRINT_DIR", "KICAD9_FOOTPRINT_DIR", "KICAD8_FOOTPRINT_DIR"):
        if os.environ.get(var):
            return os.environ[var]
    for path in ("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints",   # macOS
                 "/usr/share/kicad/footprints", "/usr/local/share/kicad/footprints"):   # Linux
        if os.path.isdir(path):
            return path
    sys.exit("KiCad footprint libraries not found: set KICAD_FP_DIR to KiCad's 'footprints' folder")


KICAD_FP = _kicad_fp_dir()
CX, CY, R = 100.0, 100.0, 19.5
out = sys.argv[1]
denom = sys.argv[2] if len(sys.argv) > 2 else "100"

# ---------------- coil parameters (see ANTENNA.md) ----------------
COIL_W = 0.30          # track width
COIL_S = 0.30          # spacing
COIL_PITCH = COIL_W + COIL_S
COIL_R0 = 18.65        # centre-line radius of the outer turn (outer copper edge 18.8)
COIL_A0 = -86.0        # start angle (deg, KiCad screen coords: -90 = 12 o'clock) = outer via / crossover
COIL_A1 = -94.0        # inner end angle (lead to the IC)
COIL_TURNS = 6 + (COIL_A0 - COIL_A1) / 360.0   # 6.022 turns, winding towards decreasing angle
VIA_R = 18.75          # outer via (coil pad 2) radius
COIL_FP = "NFC_Coil_6T_W0.3_S0.3_D37.6mm"

RING_R0, RING_R1 = 13.2, 14.0   # inner gold ring
RING_GAP = 1.1                  # mm of copper gap where a track crosses the ring
GAP_A = {"F": COIL_A0, "B": COIL_A1}   # F ring gap: crossover; B ring gap: inner lead

items = []
U = lambda: f'(uuid "{uuid.uuid4()}")'
f = lambda v: f"{v:.4f}"

def poly(pts, layer, width=0.0):
    p = " ".join(f"(xy {f(x)} {f(y)})" for x, y in pts)
    items.append(f'(gr_poly (pts {p}) (stroke (width {width}) (type solid)) (fill yes) (layer "{layer}") {U()})')

def circle(c, r, layer, width, fill=False):
    items.append(f'(gr_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0]+r)} {f(c[1])}) '
                 f'(stroke (width {width}) (type solid)) (fill {"yes" if fill else "no"}) (layer "{layer}") {U()})')

def text(s, at, layer, h, th, mirror=False):
    j = "(justify mirror)" if mirror else ""
    items.append(f'(gr_text "{s}" (at {f(at[0])} {f(at[1])}) (layer "{layer}") {U()} '
                 f'(effects (font (size {h} {h}) (thickness {th}) bold) {j}))')

def polar(r, a, c=(CX, CY)):
    return (c[0] + r*math.cos(a), c[1] + r*math.sin(a))

def sector(r0, r1, a0, a1, n=24):
    outer = [polar(r1, a0 + (a1-a0)*i/n) for i in range(n+1)]
    inner = [polar(r0, a1 - (a1-a0)*i/n) for i in range(n+1)]
    return outer + inner

def heart(cx, cy, size, flip=False):
    s = size/34.0
    pts = []
    for i in range(72):
        t = 2*math.pi*i/72
        x = 16*math.sin(t)**3
        y = 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)
        pts.append((cx + x*s, cy + (y if flip else -y)*s - (-1 if flip else 1)*1.5*s))
    return pts

def suit_shapes(kind, cx, cy, size):
    if kind == "heart":
        return [("poly", heart(cx, cy, size))]
    if kind == "diamond":
        w, h = size*0.36, size*0.5
        return [("poly", [(cx, cy-h), (cx+w, cy), (cx, cy+h), (cx-w, cy)])]
    stem = [(cx-size*0.06, cy+size*0.05), (cx+size*0.06, cy+size*0.05),
            (cx+size*0.2, cy+size*0.48), (cx-size*0.2, cy+size*0.48)]
    if kind == "spade":
        return [("poly", heart(cx, cy-size*0.06, size*0.95, flip=True)), ("poly", stem)]
    r = size*0.2  # club
    return [("circle", (cx, cy-size*0.2), r), ("circle", (cx-size*0.22, cy+size*0.1), r),
            ("circle", (cx+size*0.22, cy+size*0.1), r),
            ("poly", [(cx, cy-size*0.1), (cx+size*0.15, cy+size*0.1), (cx, cy+size*0.2), (cx-size*0.15, cy+size*0.1)]),
            ("poly", stem)]

# ---------------- outline + art ----------------
circle((CX, CY), R, "Edge.Cuts", 0.1)

for side in ("F", "B"):
    cu, mask, silk = f"{side}.Cu", f"{side}.Mask", f"{side}.SilkS"
    for k in range(6):
        a = math.radians(k*60 - 90 - 15)
        poly(sector(15.6, 18.8, a, a + math.radians(30)), silk)       # white edge spot (over the coil)
        for j in range(3):                                             # 3 thin white inserts in each gap
            b = a + math.radians(30 + 7.5 + j*7.5)
            poly(sector(16.6, 17.8, b - math.radians(0.9), b + math.radians(0.9), 4), silk)
    # inner gold ring with one gap (no closed loop)
    rc = (RING_R0 + RING_R1) / 2
    half = (RING_GAP / 2) / RING_R0
    ga = math.radians(GAP_A[side])
    ring = sector(RING_R0, RING_R1, ga + half, ga + 2*math.pi - half, 180)
    poly(ring, cu); poly(ring, mask)
    # dashed silk ring
    for k in range(36):
        a = math.radians(k*10)
        poly(sector(11.9, 12.4, a, a + math.radians(5), 4), silk)
    # four suits in gold
    for k, kind in enumerate(("spade", "heart", "club", "diamond")):
        cx, cy = polar(8.4, math.radians(-90 + k*90 + 45))
        for sh in suit_shapes(kind, cx, cy, 4.2):
            for lay in (cu, mask):
                if sh[0] == "poly": poly(sh[1], lay)
                else: circle(sh[1], sh[2], lay, 0, fill=True)
    if side == "F":
        text(denom, (CX, CY), silk, 5.0, 0.9)
    else:  # bottom: smaller and lower, the tag IC and tuning cap sit in the clear area above it
        text(denom, (CX, CY + 3.1), silk, 3.0, 0.6, mirror=True)

# ---------------- schematic link ----------------
sch = open(os.path.join(HERE, "poker-chip.kicad_sch")).read()
sch_uuid = re.search(r'^\t\(uuid "([^"]+)"\)', sch, re.M).group(1)
sym_uuid, sym_fields = {}, {}
for blk in re.findall(r'\n\t\(symbol\n(.*?)\n\t\)', sch, re.S):
    ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
    sym_uuid[ref] = re.search(r'^\t\t\(uuid "([^"]+)"\)', blk, re.M).group(1)
    sym_fields[ref] = {k: v for k, v in re.findall(r'^\t\t\(property "([^"]+)" "([^"]*)"', blk, re.M)
                       if k not in ("Reference", "Value", "Footprint")}

NETS = ["", "/LA", "/LB", "GND", "unconnected-(U1-~{FD}-Pad4)", "unconnected-(U1-VOUT-Pad7)"]
NID = {n: i for i, n in enumerate(NETS)}

# ---------------- tiny s-expression tools for library footprints ----------------
def sx_parse(s):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
    stack = [[]]
    for t in toks:
        if t == "(": stack.append([])
        elif t == ")": e = stack.pop(); stack[-1].append(e)
        else: stack[-1].append(t)
    return stack[0][0]

def sx_dump(e, ind=0):
    if not isinstance(e, list): return e
    simple = all(not isinstance(x, list) for x in e)
    if simple: return "(" + " ".join(e) + ")"
    return "(" + " ".join(x if not isinstance(x, list) else "\n" + "  "*(ind+1) + sx_dump(x, ind+1) for x in e) + ")"

def num(v): return f"{float(v):.6g}"

def flip(e):
    """Mirror a front-side footprint to the bottom side (KiCad L/R flip): x -> -x, F.* <-> B.*, mirror texts."""
    if not isinstance(e, list):
        if e.startswith('"F.'): return '"B.' + e[3:]
        if e.startswith('"B.'): return '"F.' + e[3:]
        return e
    head = e[0] if e else None
    if head in ("xy", "start", "end", "center", "mid") and len(e) >= 3:
        return [head, num(-float(e[1])), e[2]] + e[3:]
    if head == "at" and len(e) >= 3:
        r = [head, num(-float(e[1])), e[2]]
        if len(e) > 3: r.append(num((-float(e[3])) % 360))
        return r
    out_ = [flip(x) for x in e]
    if head == "effects" and not any(isinstance(x, list) and x[0] == "justify" for x in out_):
        out_.append(["justify", "mirror"])
    elif head == "effects":
        for x in out_:
            if isinstance(x, list) and x[0] == "justify" and "mirror" not in x: x.append("mirror")
    return out_

def place_fp(path, libid, ref, value, at, pad_nets, bottom=True, extra_props=None, dnp=False):
    fp = sx_parse(open(path).read())
    body = [x for x in fp[2:] if not (isinstance(x, list) and (x[0] in ("version", "generator", "generator_version", "layer")
            or (x[0] == "property" and x[1] in ('"Datasheet"', '"Description"'))))]
    if dnp:
        for x in body:
            if isinstance(x, list) and x[0] == "attr": x.append("dnp")
    for x in body:
        if isinstance(x, list) and x[0] == "property":
            if x[1] == '"Reference"':
                x[2] = f'"{ref}"'
                for y in x:
                    if isinstance(y, list) and y[0] == "layer": y[1] = '"F.Fab"'
            if x[1] == '"Value"': x[2] = f'"{value}"'
        if isinstance(x, list) and x[0] == "pad":
            n = x[1].strip('"')
            if n in pad_nets:
                net = pad_nets[n]
                x.append(["net", str(NID[net]), f'"{net}"'])
    if bottom: body = flip(body)
    props = [["property", f'"{k}"', f'"{v}"', ["at", "0", "0", "0"], ["layer", '"B.Fab"' if bottom else '"F.Fab"'],
              ["hide", "yes"], ["effects", ["font", ["size", "1", "1"]]] + ([["justify", "mirror"]] if bottom else [])]
             for k, v in {**sym_fields.get(ref, {}),
                          **(extra_props or {})}.items()]
    head = ["footprint", f'"{libid}"', ["layer", '"B.Cu"' if bottom else '"F.Cu"'], ["uuid", f'"{uuid.uuid4()}"'],
            ["at", num(at[0]), num(at[1])], ["path", f'"/{sym_uuid[ref]}"'],
            ["sheetname", '"/"'], ["sheetfile", '"poker-chip.kicad_sch"']]
    items.append(sx_dump(head + props + body))

# ---------------- coil footprint (net tie: the spiral joins pads 1 and 2) ----------------
def coil_geometry():
    """Return board-frame (B side) geometry relative to the chip centre."""
    segs, pts = [], []
    sweep = COIL_TURNS * 360.0
    n = int(round(sweep / 4.0))
    for i in range(n + 1):
        d = sweep * i / n
        a = math.radians(COIL_A0 - d)
        r = COIL_R0 - COIL_PITCH * d / 360.0
        pts.append((r*math.cos(a), r*math.sin(a)))
    p1 = pts[-1]                                                         # inner end -> pad 1 (LB)
    p2 = (VIA_R*math.cos(math.radians(COIL_A0)), VIA_R*math.sin(math.radians(COIL_A0)))  # outer via -> pad 2 (LA)
    return pts, p1, p2

def coil_fp_text(bottom, ref="AE1", value="NFC coil 2.53uH", pad_nets=None, at=(0, 0), path=None):
    pts, p1, p2 = coil_geometry()
    sx = 1 if bottom else -1           # library (front) copy is the mirror of the bottom placement
    L = (lambda s: "B." + s) if bottom else (lambda s: "F." + s)
    j = " (justify mirror)" if bottom else ""
    netp = lambda n: (f' (net {NID[pad_nets[n]]} "{pad_nets[n]}")' if pad_nets else "")
    lines = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        lines.append(f'(fp_line (start {f(sx*x0)} {f(y0)}) (end {f(sx*x1)} {f(y1)}) '
                     f'(stroke (width {COIL_W}) (type solid)) (layer "{L("Cu")}") {U()})')
    lines.append(f'(fp_line (start {f(sx*p2[0])} {f(p2[1])}) (end {f(sx*pts[0][0])} {f(pts[0][1])}) '
                 f'(stroke (width {COIL_W}) (type solid)) (layer "{L("Cu")}") {U()})')
    # fab outline of the coil band
    for rr in (COIL_R0 + COIL_W/2, COIL_R0 - COIL_PITCH*COIL_TURNS - COIL_W/2):
        lines.append(f'(fp_circle (center 0 0) (end {f(rr)} 0) (stroke (width 0.1) (type solid)) (fill no) '
                     f'(layer "{L("Fab")}") {U()})')
    hdr = (f'(footprint "{"poker-chip:" if bottom else ""}{COIL_FP}"' + ("" if bottom else ' (version 20241229) (generator "make_poker_chip")'))
    s = hdr + f' (layer "{L("Cu")}")'
    if bottom: s += f' {U()} (at {f(at[0])} {f(at[1])})'
    if path: s += f' (path "/{path}") (sheetname "/") (sheetfile "poker-chip.kicad_sch")'
    s += (f' (descr "NFC loop antenna for 39 mm poker chip: {COIL_TURNS:.3f} turns, {COIL_W} mm track, {COIL_S} mm space, '
          f'outer dia 37.6 mm, ~2.53 uH. Net tie: pad 1 = inner end, pad 2 = outer end (via to the crossover).")'
          f' (tags "NFC coil antenna net-tie")'
          f' (property "Reference" "{ref}" (at 0 -16 0) (layer "{L("Fab")}") {U()} (hide yes) (effects (font (size 1 1) (thickness 0.15)){j}))'
          f' (property "Value" "{value}" (at 0 16 0) (layer "{L("Fab")}") {U()} (hide yes) (effects (font (size 1 1) (thickness 0.15)){j}))'
          f' (property "Footprint" "poker-chip:{COIL_FP}" (at 0 0 0) (layer "{L("Fab")}") {U()} (hide yes) (effects (font (size 1 1)){j}))'
          + "".join(f' (property "{k}" "{v}" (at 0 0 0) (layer "{L("Fab")}") {U()} (hide yes) (effects (font (size 1 1)){j}))'
                    for k, v in (sym_fields.get(ref, {}) if bottom else {}).items())
          + f' (attr exclude_from_pos_files exclude_from_bom allow_missing_courtyard)'
          f' (net_tie_pad_groups "1,2") ')
    s += " ".join(lines)
    s += (f' (pad "1" smd circle (at {f(sx*p1[0])} {f(p1[1])}) (size 0.45 0.45) (layers "{L("Cu")}"){netp("1")} {U()})'
          f' (pad "2" thru_hole circle (at {f(sx*p2[0])} {f(p2[1])}) (size 0.68 0.68) (drill 0.3) (layers "*.Cu")'
          f' (remove_unused_layers no){netp("2")} {U()}))')
    return s

os.makedirs(os.path.join(HERE, "lib", "poker-chip.pretty"), exist_ok=True)
open(os.path.join(HERE, "lib", "poker-chip.pretty", COIL_FP + ".kicad_mod"), "w").write(coil_fp_text(False) + "\n")

# ---------------- parts (bottom side) ----------------
if "AE1" in sym_uuid:
    items.append(coil_fp_text(True, pad_nets={"1": "/LB", "2": "/LA"}, at=(CX, CY), path=sym_uuid["AE1"]))
if "U1" in sym_uuid:
    place_fp(os.path.join(HERE, "lib", "poker-chip.pretty", "NXP_XQFN-8_1.6x1.6mm_P0.5mm.kicad_mod"),
             "poker-chip:NXP_XQFN-8_1.6x1.6mm_P0.5mm", "U1", "NT3H2111W0FHKH", (CX, CY - 1.6),
             {"1": "/LA", "8": "/LB", "2": "GND", "3": "GND", "5": "GND", "6": "GND",
              "4": NETS[4], "7": NETS[5]}, extra_props={"MPN": "NT3H2111W0FHKH", "Manufacturer": "NXP"})
if "C1" in sym_uuid:
    place_fp(os.path.join(KICAD_FP, "Capacitor_SMD.pretty", "C_0402_1005Metric.kicad_mod"),
             "Capacitor_SMD:C_0402_1005Metric", "C1", "DNP", (CX, CY - 3.9), {"1": "/LA", "2": "/LB"}, dnp=True)

layers = """(layers (0 "F.Cu" signal) (2 "B.Cu" signal) (9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive")
 (13 "F.Paste" user) (15 "B.Paste" user) (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen")
 (1 "F.Mask" user) (3 "B.Mask" user) (17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments")
 (25 "Edge.Cuts" user) (27 "Margin" user) (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard")
 (35 "F.Fab" user) (33 "B.Fab" user))"""
nets = "\n ".join(f'(net {i} "{n}")' for i, n in enumerate(NETS))
doc = f"""(kicad_pcb (version 20241229) (generator "pcbnew") (generator_version "9.0")
 (general (thickness 1.6) (legacy_teardrops no))
 (paper "A4")
 (title_block (title "NFC poker chip") (comment 1 "NT3H2111 tag + PCB coil, bottom side"))
 {layers}
 (setup (stackup (layer "F.SilkS" (type "Top Silk Screen") (color "White")) (layer "F.Paste" (type "Top Solder Paste")) (layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01)) (layer "F.Cu" (type "copper") (thickness 0.035)) (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)) (layer "B.Cu" (type "copper") (thickness 0.035)) (layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01)) (layer "B.Paste" (type "Bottom Solder Paste")) (layer "B.SilkS" (type "Bottom Silk Screen") (color "White")) (copper_finish "ENIG") (dielectric_constraints no))
  (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no)
  (tenting front back)
  (pcbplotparams (layerselection 0x00000000_00000000_55555555_5755f5ff) (outputformat 1) (outputdirectory "")))
 {nets}
 {chr(10).join(items)}
)
"""
open(out, "w").write(doc)
print("wrote", out, len(items), "items; symbols linked:", sorted(sym_uuid))
