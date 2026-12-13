"""Slide: NeXus configuration flow of a Sardana blissdata scan with the nxs h5map.

Usage: python3 sardana_blissdata_h5map_flow.py [output path without extension]
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "sardana-blissdata-h5map-flow")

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

# lanes: (label, sublabel, fill, edge)
LANES = [
    ("nxselector\nnxsrecselector", "NXSConfigServer", "#e8f1fb", "#3f7cc0"),
    ("Sardana\nMacroServer", "GScan + blissdata\npublisher", "#eaf6ee", "#3a9a5b"),
    ("sardana-nxs-\nrecorder", "NXSH5MapBuilder +\nNXS_FileRecorder", "#fdf3e4", "#d4892a"),
    ("Redis", "blissdata scan", "#f3edf9", "#8a5cc2"),
    ("nxsblisswriter", "NXSBlissWriter", "#fcebec", "#c4505a"),
]
LANE_TOP = 79.0
LANE_H = 13.6
LABEL_W = 15.5
X0 = 1.0
X1 = 159.0

# phases (columns)
PHASES = [
    ("before the scan", 17.5, 33.0),
    ("scan setup  (GScan.__init__)", 33.0, 103.0),
    ("scan points", 103.0, 126.0),
    ("scan end", 126.0, 159.0),
]


def lane_y(i):
    """Return (bottom, top) of lane i."""
    top = LANE_TOP - i * LANE_H
    return top - LANE_H, top


ax.text(X0 + 0.5, 86.2,
        "NeXus configuration in a Sardana blissdata scan with the nxs h5map",
        fontsize=19, fontweight="bold", color=INK, va="center")
ax.text(X0 + 0.5, 82.4,
        "ScanFile scan.nxs  ·  no nx_scan_file  ·  BlissdataH5Map nxs  ·  "
        "nx_save True  ·  "
        "BlissdataScanSaver blisswriter_tango  ·  NXSBlissWriter "
        "(SaveRequestedScansOnly, SerialNoFromScanNumber)",
        fontsize=9.5, color=MUTED, va="center")

# phase headers and separators
for name, xa, xb in PHASES:
    ax.text((xa + xb) / 2, LANE_TOP + 1.6, name, ha="center", va="center",
            fontsize=10.5, fontweight="bold", color=MUTED)
    ax.plot([xa, xa], [lane_y(len(LANES) - 1)[0], LANE_TOP + 3.0],
            color=GRID, lw=1.0, ls=(0, (4, 3)), zorder=0)

# lanes
for i, (name, sub, fill, edge) in enumerate(LANES):
    y0, y1 = lane_y(i)
    ax.add_patch(FancyBboxPatch((X0, y0 + 0.35), X1 - X0, LANE_H - 0.7,
                                boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fill, ec="none", zorder=0))
    ax.add_patch(FancyBboxPatch((X0, y0 + 0.35), LABEL_W, LANE_H - 0.7,
                                boxstyle="round,pad=0,rounding_size=1.2",
                                fc=edge, ec="none", zorder=1))
    ax.text(X0 + LABEL_W / 2, (y0 + y1) / 2 + 1.6, name, ha="center",
            va="center", fontsize=10, fontweight="bold", color="white",
            linespacing=1.15, zorder=2)
    ax.text(X0 + LABEL_W / 2, (y0 + y1) / 2 - 3.1, sub, ha="center",
            va="center", fontsize=7.6, color="white", linespacing=1.1,
            zorder=2)

BOXES = {}


def box(key, lane, xa, xb, title, body, num=None):
    """Draw a step box in a lane between xa and xb."""
    y0, y1 = lane_y(lane)
    edge = LANES[lane][3]
    pad = 1.3
    bx, by, bw, bh = xa + 0.6, y0 + pad, xb - xa - 1.2, LANE_H - 2 * pad
    ax.add_patch(FancyBboxPatch((bx, by), bw, bh,
                                boxstyle="round,pad=0,rounding_size=0.9",
                                fc="white", ec=edge, lw=1.4, zorder=3))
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
    BOXES[key] = (bx, by, bw, bh)


# lane 0: nxselector / nxsrecselector / NXSConfigServer
box("select", 0, 17.5, 33.0, "Selection",
    "components and\nchannels → MG,\nprofile")
box("wconf", 0, 49.0, 79.0, "WriterConfiguration",
    "XML of the selected components\n+ dynamic component\n"
    "(or cached __configuration_<mg>__)")

# lane 1: Sardana MacroServer
box("rec", 1, 33.0, 47.0, "Recorders",
    "from ScanFile:\nNXS_FileRecorder\nscan_<ScanID>.nxs", 1)
box("create", 1, 47.0, 61.0, "Redis scan",
    "session, streams;\nfile of ScanFile:\nNXS recorder\ntaken over by nxs", 2)
box("info", 1, 61.0, 75.0, "scan_info()",
    "datadesc, snapshot …\nbuild_h5map() with\nBlissdataH5Map nxs", 3)
box("save", 1, 89.0, 103.0, "Save request",
    "SaveScan(key) on\nNXSBlissWriter,\nprepare, start", 7)
box("points", 1, 103.0, 126.0, "Records",
    "data → streams;\nNXS writeRecord()\nis a no-op", 8)
box("end", 1, 126.0, 142.5, "GScan.end()",
    "endRecordList()\n→ FINAL phase", 9)
box("finish", 1, 142.5, 159.0, "finish_scan()",
    "seal streams,\nbuilder.end(),\nclose scan", 10)

# lane 2: sardana-nxs-recorder
box("start", 2, 47.0, 61.0, "builder.start()",
    "recorder → h5map\nmode, early\nstartRecordList()", 4)
box("tree", 2, 61.0, 77.0, "In-memory tree",
    "nxswriter writer=\n'h5map': openEntry,\nINIT datasources", 5)
box("export", 2, 77.0, 89.0, "Export",
    "INIT values;\nSTEP → stream\nreferences", 6)
box("final", 2, 126.0, 159.0, "FINAL into the tree, final export",
    "end_time, end_reason, FINAL datasources;\n"
    "closeEntry / closeFile (no file written)")

# lane 3: Redis
box("h5maps", 3, 77.0, 97.0, "scan.info['h5maps']",
    "{'/…/scan_00012.nxs': h5map}\nSTEP field value:\n"
    "{'type': 'stream', 'stream': 'ct01'}")
box("streams", 3, 103.0, 126.0, "Streams",
    "ct01, mot01, …\n(Pool DataChannel /\nStreamable ctrl)")
box("h5maps2", 3, 126.0, 159.0, "h5maps updated, scan CLOSED",
    "FINAL fields added to the h5map")

# lane 4: nxsblisswriter
box("bw_take", 4, 89.0, 103.0, "Take scan",
    "skip save=False;\nwait PREPARED", "a")
box("bw_points", 4, 103.0, 126.0, "File from h5map",
    "structure + INIT,\nentry /scan_N;\nappend stream data", "b")
box("bw_final", 4, 126.0, 159.0, "update_h5map(), close",
    "FINAL fields from the final h5map;\nfile scan_00012.nxs complete", "c")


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
        connectionstyle="arc3,rad=%s" % rad, zorder=6, shrinkA=1, shrinkB=1))
    if label:
        ax.text((a[0] + b[0]) / 2 + lx, (a[1] + b[1]) / 2 + ly, label,
                fontsize=7, color=color, ha="center", va="center", zorder=7,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))


ORANGE, PURPLE, BLUE, RED, GREEN = (
    "#d4892a", "#8a5cc2", "#3f7cc0", "#c4505a", "#3a9a5b")

# MacroServer sequence
arrow(side("rec", "right"), side("create", "left"))
arrow(side("create", "right"), side("info", "left"))
arrow(side("end", "right"), side("finish", "left"))
# h5map builder chain
arrow(side("info", "bottom", dx=-4), side("start", "top", dx=4), color=ORANGE)
arrow(side("start", "right"), side("tree", "left"), color=ORANGE)
arrow(side("tree", "right"), side("export", "left"), color=ORANGE)
# writer configuration XML into the tree (crosses the MacroServer lane)
arrow((75.9, BOXES["wconf"][1]), (75.9, BOXES["tree"][1] + BOXES["tree"][3]),
      color=BLUE, label="XML", lx=2.6, ly=-1.5)
# export → scan.info, then save request
arrow(side("export", "bottom"), side("h5maps", "top", dx=-7), color=PURPLE)
arrow(side("export", "top", dx=2), side("save", "left"), color=INK,
      rad=-0.3, label="h5maps ready", lx=-1.0, ly=1.2)
# SaveScan to nxsblisswriter (crosses the recorder and Redis lanes)
arrow((100.0, BOXES["save"][1]), (100.0, BOXES["bw_take"][1] + BOXES["bw_take"][3]),
      color=RED, label="SaveScan", ly=6.8)
# nxsblisswriter reads the h5map and the streams
arrow(side("h5maps", "right", dy=-4.0), side("bw_points", "top", dx=-7.0),
      color=PURPLE, rad=-0.2, label="h5map", lx=1.2, ly=-0.1)
arrow(side("bw_take", "right"), side("bw_points", "left"), color=RED)
arrow(side("points", "bottom", dx=-5), side("streams", "top", dx=-5),
      color=GREEN, label="data", ly=6.8)
arrow(side("streams", "bottom", dx=4), side("bw_points", "top", dx=4),
      color=PURPLE, label="stream data", ly=0.0)
# scan end
arrow(side("end", "bottom"), side("final", "top", dx=-8.25), color=ORANGE)
arrow(side("finish", "bottom"), side("final", "top", dx=8.25), color=ORANGE,
      label="builder.end()", ly=0.0)
arrow(side("final", "bottom", dx=8), side("h5maps2", "top", dx=8),
      color=PURPLE)
arrow(side("h5maps2", "bottom", dx=8), side("bw_final", "top", dx=8),
      color=PURPLE)
arrow(side("bw_points", "right"), side("bw_final", "left"), color=RED)

# footer notes
notes = [
    "The NXS recorder writes no file and NXSDataWriter gets no STEP data; "
    "nxsblisswriter writes the file from the h5map and the streams.",
    "INIT datasources run at scan setup (before pre-scan hooks); "
    "CacheConfiguration speeds up the WriterConfiguration step.",
    "The file of ScanFile is saved by nxsblisswriter as nxs declares "
    "NXS_FileRecorder in file_recorders (sardana-nxs-recorder >= 3.42.3). "
    "If the builder fails, the NXS recorder also writes the file itself.",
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
