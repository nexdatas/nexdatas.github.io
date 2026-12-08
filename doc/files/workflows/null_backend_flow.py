"""Slide: NeXus configuration flow of a scan without a scan control system.

Usage: python3 null_backend_flow.py [output path without extension]
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "null-backend-flow")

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
    ("nxselector\nnxsrecselector", "NXSRecSelector\n(Backend null) +\nNXSConfigServer", "#e8f1fb", "#3f7cc0"),
    ("Client\nprogram", "your scan script,\ne.g. Python", "#eaf6ee", "#3a9a5b"),
    ("NXSDataWriter", "Tango server", "#f3edf9", "#8a5cc2"),
    ("NeXus file", "scan.nxs", "#fcebec", "#c4505a"),
]
LANE_TOP = 79.0
LANE_H = 16.0
LABEL_W = 15.5
X0 = 1.0
X1 = 159.0

# phases (columns)
PHASES = [
    ("before the scan", 17.5, 33.0),
    ("scan start", 33.0, 97.0),
    ("scan points", 97.0, 122.0),
    ("scan end", 122.0, 159.0),
]


def lane_y(i):
    """Return (bottom, top) of lane i."""
    top = LANE_TOP - i * LANE_H
    return top - LANE_H, top


ax.text(X0 + 0.5, 86.2,
        "NeXus configuration in a scan without a scan control system",
        fontsize=19, fontweight="bold", color=INK, va="center")
ax.text(X0 + 0.5, 82.4,
        "NXSRecSelector Backend null  ·  no Sardana, no BLISS  ·  "
        "client with WriterConfiguration of nxsrecconfig  ·  "
        "NXSDataWriter (WriterDevice of the selector)",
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
    "components and\ndatasources →\nprofile (MntGrp),\nno measurement group")
box("wconf", 0, 49.0, 81.0, "WriterConfiguration",
    "profile components + dynamic\ncomponent of the client channels\n"
    "→ XML; the dynamic component\nis removed afterwards")

# lane 1: client program
box("setup", 1, 33.0, 49.0, "Scan setup",
    "channels with dtype;\nserialno = next free\nscan_<n>, title,\nfilename, npoints", 1)
box("create", 1, 49.0, 65.0, "create()",
    "fetchProfile,\ncreate(envrec,\nuserdata) → XML", 2)
box("open", 1, 81.0, 97.0, "Open",
    "OpenFile, XMLSettings,\nINIT JSONRecord with\nscan_title, filename,\n…; OpenEntry", 3)
box("points", 1, 97.0, 122.0, "Record",
    "Record('{\"data\": …}')\nwith the values of the\nchannels at every point", 4)
box("final", 1, 122.0, 159.0, "Close",
    "FINAL JSONRecord (end_time, end_reason);\n"
    "CloseEntry, CloseFile, also after errors", 5)

# lane 2: NXSDataWriter
box("w_open", 2, 81.0, 97.0, "Open",
    "openFile; openEntry:\nparse the XML, create\ngroups and fields,\nINIT datasources", "a")
box("w_rec", 2, 97.0, 122.0, "record",
    "STEP datasources:\nCLIENT values from JSON,\nTango attributes, …", "b")
box("w_close", 2, 122.0, 159.0, "closeEntry, closeFile",
    "FINAL datasources (end_time, …);\nclose the entry and the file", "c")

# lane 3: NeXus file
box("f_open", 3, 81.0, 97.0, "File created",
    "NXentry /scan_<n>,\nappended to the\nfile; INIT values")
box("f_rec", 3, 97.0, 122.0, "STEP data",
    "one row appended\nper scan point")
box("f_close", 3, 122.0, 159.0, "File complete",
    "FINAL fields written;\nscan.nxs closed")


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

# client sequence
arrow(side("setup", "right"), side("create", "left"))
arrow(side("create", "right"), side("open", "left"))
# profile and channels to the selector, XML back
CREATE_TOP = BOXES["create"][1] + BOXES["create"][3]
WCONF_BOTTOM = BOXES["wconf"][1]
arrow((54.0, CREATE_TOP), (54.0, WCONF_BOTTOM), color=GREEN,
      label="channels", lx=-3.6, ly=0.0)
arrow((60.0, WCONF_BOTTOM), (60.0, CREATE_TOP), color=BLUE,
      label="XML", lx=2.2, ly=0.0)
# client → writer → file
arrow(side("open", "bottom"), side("w_open", "top"), color=GREEN,
      label="commands", ly=0.0)
arrow(side("w_open", "bottom"), side("f_open", "top"), color=PURPLE)
arrow(side("points", "bottom"), side("w_rec", "top"), color=GREEN,
      label="JSON per point", ly=0.0)
arrow(side("w_rec", "bottom"), side("f_rec", "top"), color=PURPLE)
arrow(side("final", "bottom"), side("w_close", "top"), color=GREEN)
arrow(side("w_close", "bottom"), side("f_close", "top"), color=PURPLE)
# file grows
arrow(side("f_open", "right"), side("f_rec", "left"), color=RED)
arrow(side("f_rec", "right"), side("f_close", "left"), color=RED)

# footer notes
notes = [
    "NXSRecSelector with Backend null: profiles, components and datasources "
    "without Sardana or BLISS; its scan environment is kept in memory.",
    "The client is your own program, e.g. null_backend_scan.py of the "
    "documentation; the channels of the client are CLIENT datasources.",
    "With the Writer property redis, NXSDataWriter publishes the scan to "
    "blissdata instead and NXSBlissWriter writes the file.",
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
