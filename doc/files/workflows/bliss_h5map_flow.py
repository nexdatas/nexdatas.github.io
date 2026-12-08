"""Slide: NeXus configuration flow of a BLISS scan with nxsrecselector profiles,
with the differences to the Sardana blissdata flow marked.

Usage: python3 bliss_h5map_flow.py [output path without extension]
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "bliss-h5map-flow")

plt.rcParams["font.family"] = "DejaVu Sans"
# stable ids of the svg elements
plt.rcParams["svg.hashsalt"] = "nexdatas"
fig = plt.figure(figsize=(16, 9), dpi=150)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 160)
ax.set_ylim(0, 90)
ax.axis("off")

INK = "#1f2933"
MUTED = "#52606d"
GRID = "#cbd2d9"
DIFF = "#c2410c"
ORANGE, PURPLE, BLUE, RED, GREEN = (
    "#d4892a", "#8a5cc2", "#3f7cc0", "#c4505a", "#3a9a5b")

LANES = [
    ("nxselector\nnxsrecselector", "BlissBackend +\nNXSConfigServer", "#e8f1fb", BLUE),
    ("BLISS\nsession", "scan, user scan\nmetadata, publisher", "#eaf6ee", GREEN),
    ("nxsrecconfig\nin BLISS", "NXSScanMeta +\nBlissH5Map + nxsds", "#fdf3e4", ORANGE),
    ("Redis", "blissdata scan", "#f3edf9", PURPLE),
    ("blisswriter", "BLISS writer\nnexus / mapping", "#fcebec", RED),
    ("nxsblisswriter", "BLISS writer\nexternal", "#fdf0f3", "#a8325e"),
]
LANE_TOP = 79.0
LANE_H = 11.3
LABEL_W = 15.5
X0 = 1.0
X1 = 159.0

PHASES = [
    ("before the scan", 17.5, 41.0),
    ("scan start  (START metadata)", 41.0, 101.0),
    ("scan points", 101.0, 124.0),
    ("scan end  (END metadata)", 124.0, 159.0),
]


def lane_y(i):
    top = LANE_TOP - i * LANE_H
    return top - LANE_H, top


ax.text(X0 + 0.5, 86.2,
        "NeXus configuration in a BLISS scan with nxsrecselector profiles",
        fontsize=19, fontweight="bold", color=INK, va="center")


def text_end(t):
    """Return the right end of a drawn text in data coordinates."""
    renderer = fig.canvas.get_renderer()
    bbox = t.get_window_extent(renderer=renderer)
    return ax.transData.inverted().transform((bbox.x1, bbox.y0))[0]


sub = ax.text(X0 + 0.5, 82.4,
              "nxsmeta = NXSScanMeta()  ·  nxsmeta.register(links=True)  ·  "
              "nxselector with the BLISS backend  ·  boxes marked",
              fontsize=9.5, color=MUTED, va="center")
key = ax.text(text_end(sub) + 1.2, 82.4, "≠ sardana", fontsize=8.5,
              color="white", fontweight="bold", va="center",
              bbox=dict(boxstyle="round,pad=0.25", fc=DIFF, ec="none"))
ax.text(text_end(key) + 1.0, 82.4, "differ from the Sardana flow",
        fontsize=9.5, color=MUTED, va="center")

for name, xa, xb in PHASES:
    ax.text((xa + xb) / 2, LANE_TOP + 1.6, name, ha="center", va="center",
            fontsize=10.5, fontweight="bold", color=MUTED)
    ax.plot([xa, xa], [lane_y(len(LANES) - 1)[0], LANE_TOP + 3.0],
            color=GRID, lw=1.0, ls=(0, (4, 3)), zorder=0)

for i, (name, sub, fill, edge) in enumerate(LANES):
    y0, y1 = lane_y(i)
    ax.add_patch(FancyBboxPatch((X0, y0 + 0.35), X1 - X0, LANE_H - 0.7,
                                boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fill, ec="none", zorder=0))
    ax.add_patch(FancyBboxPatch((X0, y0 + 0.35), LABEL_W, LANE_H - 0.7,
                                boxstyle="round,pad=0,rounding_size=1.2",
                                fc=edge, ec="none", zorder=1))
    ax.text(X0 + LABEL_W / 2, (y0 + y1) / 2 + 1.4, name, ha="center",
            va="center", fontsize=10, fontweight="bold", color="white",
            linespacing=1.15, zorder=2)
    ax.text(X0 + LABEL_W / 2, (y0 + y1) / 2 - 2.6, sub, ha="center",
            va="center", fontsize=7.6, color="white", linespacing=1.1,
            zorder=2)

BOXES = {}


def box(key, lane, xa, xb, title, body, num=None, diff=False):
    """Draw a step box; diff marks a difference to the Sardana flow."""
    y0, y1 = lane_y(lane)
    edge = LANES[lane][3]
    pad = 0.9
    bx, by, bw, bh = xa + 0.6, y0 + pad, xb - xa - 1.2, LANE_H - 2 * pad
    ax.add_patch(FancyBboxPatch((bx, by), bw, bh,
                                boxstyle="round,pad=0,rounding_size=0.9",
                                fc="white", ec=DIFF if diff else edge,
                                lw=2.2 if diff else 1.4, zorder=3))
    tx = bx + 1.0
    if num is not None:
        ax.add_patch(plt.Circle((bx + 2.0, by + bh - 2.0), 1.35, fc=edge,
                                ec="none", zorder=4))
        ax.text(bx + 2.0, by + bh - 2.0, str(num), ha="center", va="center",
                fontsize=8, fontweight="bold", color="white", zorder=5)
        tx = bx + 4.0
    ax.text(tx, by + bh - 2.0, title, ha="left", va="center", fontsize=8.6,
            fontweight="bold", color=INK, zorder=5)
    ax.text(bx + 1.0, by + bh - 4.4, body, ha="left", va="top", fontsize=7.4,
            color=MUTED, linespacing=1.25, zorder=5)
    if diff:
        # on the top border, i.e. never over the text of the box
        ax.text(bx + bw - 0.8, by + bh, "≠ sardana", ha="right",
                va="center", fontsize=6.6, color="white", fontweight="bold",
                zorder=6, bbox=dict(boxstyle="round,pad=0.2", fc=DIFF,
                                    ec="none"))
    BOXES[key] = (bx, by, bw, bh)


# lane 0: nxselector / nxsrecselector
box("select", 0, 17.5, 41.0, "Selection",
    "components and channels;\nBlissBackend stores them in\n"
    "Redis keys nxsselector:<session>:*", diff=True)
box("wconf", 0, 55.0, 85.0, "WriterConfiguration",
    "XML of the profile of the active\nBLISS measurement group\n"
    "(same NXSConfigServer components)")

# lane 1: BLISS session
box("bstart", 1, 41.0, 55.0, "Scan start",
    "scan_info: filename,\nchannels …; user\nscan metadata START", 1,
    diff=True)
box("bmap", 1, 85.0, 101.0, "BLISS h5map",
    "scan_info_to_h5map():\nentry N.1, instrument,\nmeasurement", 4,
    diff=True)
box("bpts", 1, 101.0, 124.0, "Counters",
    "BLISS counters\n→ streams", 6)
box("bend", 1, 124.0, 141.0, "Scan end",
    "user scan metadata\nEND; h5map again", 7)
box("bclose", 1, 141.0, 159.0, "Close",
    "final metadata,\nfinal h5maps,\nscan CLOSED", 9)

# lane 2: nxsrecconfig in BLISS
box("reg", 2, 17.5, 41.0, "Registration (once)",
    "NXSScanMeta().register(links=True)\nuser scan metadata \"\" (START|END)\n"
    "+ BlissH5Map hook", diff=True)
box("mstart", 2, 41.0, 70.0, "NXSScanMeta.start()",
    "in-process nxswriter, writer='h5map':\nopenEntry → INIT datasources\n"
    "→ INIT fields as entry metadata", 2, diff=True)
box("overlay", 2, 70.0, 85.0, "STEP overlay",
    "STEP fields of the\nprofile → stream\nnames of channels", 3)
box("hook", 2, 85.0, 101.0, "Hook",
    "adds STEP fields at\nNeXus paths as soft\nlinks to BLISS data", 5,
    diff=True)
box("nxsds", 2, 101.0, 117.0, "nxsds counters",
    "profile STEP data-\nsources without BLISS\ncounters (TANGO, DB …)",
    diff=True)
box("mend", 2, 124.0, 159.0, "NXSScanMeta.end()  +  hook",
    "FINAL record (end_time), closeEntry\n→ FINAL fields as entry metadata;\n"
    "hook adds the links to the final h5map", 8, diff=True)

# lane 3: Redis
box("info", 3, 55.0, 101.0, "scan.info",
    "user scan metadata: INIT fields of the profile\n"
    "h5maps: BLISS layout + this metadata + profile links\n"
    "(Sardana: the h5map is the profile tree only)", diff=True)
box("streams", 3, 101.0, 124.0, "Streams",
    "BLISS counters\nand nxsds")
box("info2", 3, 124.0, 159.0, "Final scan.info",
    "FINAL metadata, final h5maps")

# lane 4: blisswriter, lane 5: nxsblisswriter (one of them per session)
box("cfg4", 4, 17.5, 55.0, "Setup",
    "SCAN_SAVING.writer = 'nexus' or 'mapping'\n"
    "+ BlissWriter Tango device of the session", diff=True)
box("bw", 4, 55.0, 106.0, "blisswriter",
    "mapping: BLISS calls SaveScan, scan_state …\n"
    "writes entry N.1 + metadata + STEP links;\ncompression, disk warnings",
    diff=True)
box("bwend", 4, 124.0, 150.0, "Final file",
    "FINAL metadata and\nlinks; file closed")
box("cfg5", 5, 17.5, 55.0, "Setup",
    "SCAN_SAVING.writer = 'external' (BLISS\n"
    "writes nothing); NXSBlissWriter: Session,\n"
    "SaveRequestedScansOnly False", diff=True)
box("nx", 5, 55.0, 124.0, "nxsblisswriter  (session listener)",
    "BLISS calls nothing; picks the scans of its Session, skips save=False;\n"
    "writes the same h5map: entry N.1, metadata, STEP links, Lima VDS\n"
    "(external_binary_dataset items are skipped)", diff=True)
box("nxend", 5, 124.0, 159.0, "update_h5map(), close",
    "FINAL fields from the final h5map;\nBLISS numbers scans from its entries")


def side(key, where, dx=0.0, dy=0.0):
    bx, by, bw, bh = BOXES[key]
    x, y = {
        "top": (bx + bw / 2, by + bh),
        "bottom": (bx + bw / 2, by),
        "left": (bx, by + bh / 2),
        "right": (bx + bw, by + bh / 2),
    }[where]
    return (x + dx, y + dy)


def arrow(a, b, color=INK, rad=0.0, label=None, lx=0.0, ly=0.0):
    ax.add_patch(FancyArrowPatch(
        a, b, arrowstyle="-|>", mutation_scale=11, color=color, lw=1.3,
        connectionstyle="arc3,rad=%s" % rad, zorder=7, shrinkA=1, shrinkB=1))
    if label:
        ax.text((a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly, label,
                fontsize=7, color=color, ha="center", va="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))


# BLISS calls the registered metadata at the start
arrow(side("bstart", "bottom"), side("mstart", "top", dx=-7.5),
      color=GREEN, label="START", lx=1.8)
# selection → configuration
arrow(side("select", "right"), side("wconf", "left"), color=BLUE)
# configuration XML into NXSScanMeta (crosses the BLISS lane in a free gap)
arrow((62.0, BOXES["wconf"][1]), (62.0, BOXES["mstart"][1] + BOXES["mstart"][3]),
      color=BLUE, label="XML", lx=2.6)
arrow(side("mstart", "right"), side("overlay", "left"), color=ORANGE)
arrow(side("overlay", "right"), side("hook", "left"), color=ORANGE)
# BLISS h5map generation calls the hook
arrow(side("bmap", "bottom", dx=-3), side("hook", "top", dx=-3), color=GREEN,
      label="calls", lx=-2.6)
arrow(side("hook", "top", dx=3.5), side("bmap", "bottom", dx=3.5),
      color=ORANGE)
# INIT metadata and h5maps to Redis
arrow(side("mstart", "bottom", dx=4), side("info", "top", dx=-15),
      color=ORANGE, label="INIT metadata", lx=1.0)
arrow(side("hook", "bottom"), side("info", "top", dx=13.5), color=ORANGE,
      label="h5maps", lx=0.5)
# points
arrow((120.5, BOXES["bpts"][1]), (120.5, BOXES["streams"][1] + BOXES["streams"][3]),
      color=GREEN)
arrow(side("nxsds", "bottom"), side("streams", "top", dx=-3.5),
      color=ORANGE)
# end
arrow(side("bend", "bottom"), side("mend", "top", dx=-8.25), color=GREEN,
      label="END", lx=1.6)
arrow(side("bend", "right"), side("bclose", "left"))
arrow(side("mend", "bottom"), side("info2", "top"), color=ORANGE)
# writers read scan.info and the streams (lane 4 leaves gaps for lane 5)
arrow(side("info", "bottom", dx=-8), side("bw", "top", dx=-5.5),
      color=PURPLE, label="metadata + h5map", lx=0.5)
arrow((104.0, BOXES["streams"][1]), (104.0, BOXES["bw"][1] + BOXES["bw"][3]),
      color=PURPLE)
arrow((115.0, BOXES["streams"][1]), (115.0, BOXES["nx"][1] + BOXES["nx"][3]),
      color=PURPLE, label="same h5map\n+ streams", ly=-1.0)
arrow(side("info2", "bottom", dx=-4.5), side("bwend", "top", dx=0.3),
      color=PURPLE)
arrow((154.5, BOXES["info2"][1]), (154.5, BOXES["nxend"][1] + BOXES["nxend"][3]),
      color=PURPLE)
arrow(side("nx", "right"), side("nxend", "left"), color="#a8325e")
# one writer per session
yb = lane_y(4)[0]
ax.text(31.0, yb, "either / or  —  both write the same file name",
        ha="center", va="center", fontsize=7.4, fontweight="bold",
        color=RED, zorder=8,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=RED, lw=1.0))

notes = [
    "BLISS builds the h5map; nexdatas only adds INIT/FINAL fields as "
    "entry metadata and STEP fields as links  (Sardana: the h5map is "
    "the profile tree only).",
    "No MacroServer or NXS recorder: NXSScanMeta runs inside the BLISS "
    "session. One writer per session: blisswriter (writer 'nexus' / "
    "'mapping') or nxsblisswriter (writer 'external').",
    "The BLISS h5map hook API (bliss.scanning.h5map_hooks) is only on "
    "a local branch; otherwise scan_info_to_h5map is wrapped. "
    "Not yet tested in a real BLISS session.",
]
for k, line in enumerate(notes):
    ax.text(X0 + 0.5, 7.4 - k * 2.6, "•  " + line, fontsize=8.6,
            color=MUTED, va="center")

# formats, e.g. "svg" for the documentation
FORMATS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["png", "svg", "pdf"]
for ext in FORMATS:
    # no creation date, so that unchanged diagrams give the same files
    fig.savefig("%s.%s" % (OUT, ext), dpi=150, facecolor="white",
                metadata={"svg": {"Date": None}, "pdf": {"CreationDate": None}}.get(ext))
print("written", OUT)
