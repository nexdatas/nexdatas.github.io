"""Slide: NeXus configuration flow of a Sardana scan with the XML configuration, blissdata and nxsblisswriter.

Usage: python3 sardana_xml_redis_flow.py [output path without extension]
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "sardana-xml-redis-flow")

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
    ("nxselector\nnxsrecselector", "NXSRecSelector +\nNXSConfigServer", "#e8f1fb", "#3f7cc0"),
    ("Sardana\nMacroServer", "GScan", "#eaf6ee", "#3a9a5b"),
    ("sardana-nxs-\nrecorder", "NXS_FileRecorder", "#fdf3e4", "#d4892a"),
    ("NXSDataWriter", "Writer: redis", "#eef0f3", "#52606d"),
    ("Redis", "blissdata scan", "#f3edf9", "#8a5cc2"),
    ("nxsblisswriter", "NXSBlissWriter", "#fcebec", "#c4505a"),
]
LANE_TOP = 79.0
LANE_H = 11.4
LABEL_W = 15.5
X0 = 1.0
X1 = 159.0

# phases (columns)
PHASES = [
    ("before the scan", 17.5, 33.0),
    ("scan start  (GScan.start → startRecordList)", 33.0, 97.0),
    ("scan points", 97.0, 122.0),
    ("scan end", 122.0, 159.0),
]


def lane_y(i):
    """Return (bottom, top) of lane i."""
    top = LANE_TOP - i * LANE_H
    return top - LANE_H, top


ax.text(X0 + 0.5, 86.2,
        "NeXus configuration in a Sardana scan with blissdata and "
        "nxsblisswriter, without h5map",
        fontsize=18, fontweight="bold", color=INK, va="center")
ax.text(X0 + 0.5, 82.4,
        "ScanFile scan.nxs  ·  no BlissdataH5Map  ·  NXS_FileRecorder  ·  "
        "NXSDataWriter Writer redis?redisurl=…&session=…  ·  "
        "nxsblisswriter (scans of the session)",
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
box("wconf", 0, 49.0, 81.0, "WriterConfiguration",
    "XML of the selected components\n+ dynamic component\n"
    "(or cached __configuration_<mg>__)")

# lane 1: Sardana MacroServer
box("rec", 1, 33.0, 47.0, "Recorders",
    "from ScanFile:\nNXS_FileRecorder\nscan_<ScanID>.nxs", 1)
box("hooks", 1, 47.0, 61.0, "Pre-scan",
    "pre-scan hooks run\nbefore the\nrecorders start", 2)
box("start", 1, 61.0, 75.0, "start()",
    "GScan.start():\ndata.start() →\nstartRecordList()", 3)
box("points", 1, 97.0, 122.0, "Records",
    "one record per point:\ncounters, motors, …\n→ writeRecord()", 6)
box("end", 1, 122.0, 140.5, "GScan.end()",
    "data.end() →\nendRecordList()", 8)
box("post", 1, 140.5, 159.0, "Post-scan",
    "ScanHistory,\npost-scan hooks", 10)

# lane 2: sardana-nxs-recorder
box("conf", 2, 61.0, 81.0, "Configuration",
    "profile and MG check,\nwriter device; INIT vars\n→ XML + INIT JSON", 4)
box("open", 2, 81.0, 97.0, "Open",
    "openFile, xmlsettings,\nINIT jsonrecord,\nopenEntry", 5)
box("write", 2, 97.0, 122.0, "writeRecord()",
    "STEP jsonrecord (vars);\nrecord('{\"data\": …}')", 7)
box("final", 2, 122.0, 159.0, "endRecordList()",
    "end_time, end_reason → FINAL jsonrecord;\n"
    "closeEntry, closeFile", 9)

# lane 3: NXSDataWriter with the redis writer
box("w_open", 3, 81.0, 97.0, "openEntry",
    "INIT datasources,\nXML log field;\ncreate the scan", "a")
box("w_rec", 3, 97.0, 122.0, "record",
    "STEP datasources → streams;\n1st record: channels,\nprepare + start the scan", "b")
box("w_close", 3, 122.0, 159.0, "closeEntry",
    "FINAL datasources → snapshot;\n"
    "seal streams, end_time, end_reason, close", "c")

# lane 4: Redis
box("r_info", 4, 81.0, 97.0, "scan.info",
    "filename; snapshot:\nINIT items + XML\n(strategy, nexus_path)")
box("r_streams", 4, 97.0, 122.0, "Streams",
    "one stream per STEP field;\ndatadesc with nexus_path")
box("r_closed", 4, 122.0, 159.0, "snapshot updated, scan CLOSED",
    "FINAL items added to the snapshot")

# lane 5: nxsblisswriter
box("bw_points", 5, 97.0, 122.0, "File from XML",
    "PREPARED: structure from\nnxsdatawriter_xmlsettings,\nINIT items, stream data", "d")
box("bw_final", 5, 122.0, 159.0, "FINAL items, close",
    "FINAL snapshot items at their nexus_path;\n"
    "file scan_00012.nxs complete", "e")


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


ORANGE, PURPLE, BLUE, RED, GREEN, GREY = (
    "#d4892a", "#8a5cc2", "#3f7cc0", "#c4505a", "#3a9a5b", "#52606d")

# MacroServer sequence
arrow(side("rec", "right"), side("hooks", "left"))
arrow(side("hooks", "right"), side("start", "left"))
arrow(side("end", "right"), side("post", "left"))
# recorder start
arrow(side("start", "bottom"), side("conf", "top", dx=-3), color=GREEN)
arrow(side("conf", "right"), side("open", "left"), color=ORANGE)
# writer configuration XML into the recorder (crosses the MacroServer lane)
arrow((78.0, BOXES["wconf"][1]), (78.0, BOXES["conf"][1] + BOXES["conf"][3]),
      color=BLUE, label="XML", lx=2.6, ly=-1.5)
# recorder → NXSDataWriter → Redis
arrow(side("open", "bottom"), side("w_open", "top"), color=ORANGE,
      label="commands", ly=0.0)
arrow(side("w_open", "bottom"), side("r_info", "top"), color=GREY)
arrow(side("points", "bottom"), side("write", "top"), color=GREEN)
arrow(side("write", "bottom"), side("w_rec", "top"), color=ORANGE,
      label="JSON per point", ly=0.0)
arrow(side("w_rec", "bottom"), side("r_streams", "top"), color=GREY)
arrow(side("end", "bottom"), side("final", "top", dx=-8.25), color=GREEN)
arrow(side("final", "bottom"), side("w_close", "top"), color=ORANGE)
arrow(side("w_close", "bottom"), side("r_closed", "top"), color=GREY)
# nxsblisswriter reads the scan
arrow(side("r_info", "bottom"), side("bw_points", "left"),
      color=PURPLE, rad=0.35, label="XML, INIT", lx=-2.0, ly=-1.0)
arrow(side("r_streams", "bottom", dx=4), side("bw_points", "top", dx=4),
      color=PURPLE, label="stream data", ly=0.0)
arrow(side("r_closed", "bottom"), side("bw_final", "top"), color=PURPLE)
arrow(side("bw_points", "right"), side("bw_final", "left"), color=RED)

# footer notes
notes = [
    "NXSDataWriter with the redis writer writes no file: it runs the "
    "datasources and publishes the scan; nxsblisswriter writes the file.",
    "The XML configuration only gives the file structure to nxsblisswriter; "
    "the values come from the snapshot (INIT, FINAL) and the streams (STEP).",
    "AddingLogs must stay on: the XML reaches Redis as the log field of the "
    "datasource nxsdatawriter_xmlsettings. Sardana's own publisher isn't used.",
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
