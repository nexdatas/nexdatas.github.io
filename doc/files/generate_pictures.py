#!/usr/bin/env python3
"""Generates the overview pictures of the documentation.

The pictures are static SVG files with icons of Font Awesome Free
(https://fontawesome.com, icons licensed under CC BY 4.0).

Usage::

    python3 generate_pictures.py [fa6-solid.json]

The icon set is downloaded from unpkg if it is not given.
"""

import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

ICONS_URL = "https://unpkg.com/@iconify-json/fa6-solid@1.2.4/icons.json"
OUTDIR = os.path.dirname(os.path.abspath(__file__))

FONT = "Helvetica, Arial, sans-serif"
CARD_FILL = "#f3f6fd"
CARD_STROKE = "#4f6fd8"
ICON_COLOR = "#3b5bdb"
FILE_FILL = "#eefaf1"
FILE_STROKE = "#2f9e44"
FILE_ICON = "#2b8a3e"
TEXT = "#1f2937"
SUBTEXT = "#374151"
ARROW = "#5c6470"


def load_icons(path=None):
    if path:
        with open(path) as fl:
            return json.load(fl)
    with urllib.request.urlopen(ICONS_URL) as response:
        return json.load(response)


class Picture:
    """ a simple SVG picture with cards, icons and arrows """

    def __init__(self, icons, width, height):
        self.icons = icons
        self.width = width
        self.height = height
        self.items = []
        self.labels = []

    def icon(self, name, x, y, size, color):
        """ an icon with its top left corner at (x, y) """
        data = self.icons["icons"][name]
        width = data.get("width", self.icons.get("width", 512))
        height = data.get("height", self.icons.get("height", 512))
        scale = size / max(width, height)
        dx = x + (size - width * scale) / 2
        dy = y + (size - height * scale) / 2
        self.items.append(
            '<g transform="translate(%.1f %.1f) scale(%.4f)" fill="%s" '
            'color="%s">%s</g>'
            % (dx, dy, scale, color, color, data["body"]))

    def text(self, x, y, text, size, weight="normal", color=TEXT,
             anchor="middle"):
        self.items.append(
            '<text x="%.1f" y="%.1f" font-family="%s" font-size="%d" '
            'font-weight="%s" fill="%s" text-anchor="%s">%s</text>'
            % (x, y, FONT, size, weight, color, anchor, escape(text)))

    def card(self, x, y, w, h, icon, title, lines, fill=CARD_FILL,
             stroke=CARD_STROKE, icon_color=ICON_COLOR, icon_size=46):
        """ a card with an icon, a bold title and description lines """
        self.items.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="14" '
            'fill="%s" stroke="%s" stroke-width="2"/>'
            % (x, y, w, h, fill, stroke))
        self.icon(icon, x + (w - icon_size) / 2, y + 14, icon_size,
                  icon_color)
        cy = y + 14 + icon_size + 28
        self.text(x + w / 2, cy, title, 20, "bold")
        for line in lines:
            cy += 22
            self.text(x + w / 2, cy, line, 16, color=SUBTEXT)

    def arrow(self, points, label=None, label_at=None, dashed=False):
        """ an arrow along the points with an optional label """
        path = "M %.1f %.1f " % points[0] + " ".join(
            "L %.1f %.1f" % p for p in points[1:])
        self.items.append(
            '<path d="%s" fill="none" stroke="%s" stroke-width="2.5" '
            '%smarker-end="url(#arrowhead)"/>'
            % (path, ARROW, 'stroke-dasharray="7 6" ' if dashed else ""))
        if label:
            lines = label.split("\n")
            x, y = label_at
            width = max(len(line) for line in lines) * 8.4 + 14
            height = 20 * len(lines) + 8
            self.labels.append(
                '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" '
                'fill="white" fill-opacity="0.92"/>'
                % (x - width / 2, y - height / 2, width, height))
            for i, line in enumerate(lines):
                ly = y - height / 2 + 4 + 15 + i * 20
                self.labels.append(
                    '<text x="%.1f" y="%.1f" font-family="%s" font-size="15" '
                    'font-style="italic" fill="%s" text-anchor="middle">%s'
                    '</text>' % (x, ly, FONT, SUBTEXT, escape(line)))

    def save(self, name, title):
        svg = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
            'width="%d" height="%d" role="img">' % (
                self.width, self.height, self.width, self.height),
            '<title>%s</title>' % escape(title),
            '<defs><marker id="arrowhead" viewBox="0 0 10 10" refX="9" '
            'refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M 0 0 L 10 5 L 0 10 z" fill="%s"/></marker></defs>'
            % ARROW,
            '<rect width="100%" height="100%" fill="white"/>',
        ] + self.items + self.labels + ['</svg>']
        with open(os.path.join(OUTDIR, name), "w") as fl:
            fl.write("\n".join(svg) + "\n")


def overview(icons):
    """ the big picture: who does what during a scan """
    pic = Picture(icons, 900, 560)
    w, h = 230, 170
    col = [30, 335, 640]
    row = [30, 360]
    pic.card(col[0], row[0], w, h, "user-gear", "You",
             ["start a scan,", "e.g. ascan"])
    pic.card(col[1], row[0], w, h, "desktop", "Control software",
             ["Sardana or BLISS", "runs the scan"])
    pic.card(col[2], row[0], w, h, "microscope", "Beamline devices",
             ["motors, counters,", "detectors"])
    pic.card(col[0], row[1], w, h, "list-check", "Configuration",
             ["what to store", "and where"])
    pic.card(col[1], row[1], w, h, "pen-to-square", "NeXus writer",
             ["collects the data,", "writes the file"])
    pic.card(col[2], row[1], w, h, "file-lines", "NeXus file",
             ["data and metadata", "of the experiment"],
             fill=FILE_FILL, stroke=FILE_STROKE, icon_color=FILE_ICON)

    mid = row[0] + h / 2
    pic.arrow([(col[0] + w, mid), (col[1] - 4, mid)])
    pic.arrow([(col[1] + w, mid), (col[2] - 4, mid)], "controls",
              ((col[1] + w + col[2]) / 2, mid - 24))
    cx = col[1] + w / 2
    pic.arrow([(cx, row[0] + h), (cx, row[1] - 4)], "scan steps,\nclient data",
              (cx, (row[0] + h + row[1]) / 2))
    mid2 = row[1] + h / 2
    pic.arrow([(col[0] + w, mid2), (col[1] - 4, mid2)], "file layout",
              ((col[0] + w + col[1]) / 2, mid2 - 24))
    pic.arrow([(col[1] + w, mid2), (col[2] - 4, mid2)])
    pic.arrow([(col[2] + 40, row[0] + h), (col[1] + w - 30, row[1] - 4)],
              "measured\nvalues", (col[2] + 15, (row[0] + h + row[1]) / 2 - 8))
    rx = col[2] + w - 45
    pic.arrow([(rx, row[0] + h), (rx, row[1] - 4)],
              "large detector\nimages, linked",
              (rx + 10, (row[0] + h + row[1]) / 2 + 30), dashed=True)
    pic.save("overview.svg", "How NeXDaTaS stores the data of a scan")


def components(icons):
    """ reusable components merged into one configuration """
    pic = Picture(icons, 940, 530)
    names = [("Detector", "camera"),
             ("Monochromator", "magnifying-glass-chart"),
             ("Sample", "flask"), ("Default", "puzzle-piece")]
    y = 20
    for name, icon in names:
        pic.items.append(
            '<rect x="20" y="%d" width="270" height="100" rx="14" fill="%s" '
            'stroke="%s" stroke-width="2"/>' % (y, CARD_FILL, CARD_STROKE))
        pic.icon(icon, 40, y + 28, 44, ICON_COLOR)
        pic.text(100, y + 46, name, 20, "bold", anchor="start")
        pic.text(100, y + 72, "component", 16, color=SUBTEXT, anchor="start")
        y += 120
    w, h = 250, 190
    pic.card(360, 150, w, h, "list-check", "You select",
             ["the components", "for the experiment,", "e.g. in nxselector"])
    pic.card(670, 150, w, h, "sitemap", "File layout",
             ["one configuration:", "groups, fields and",
              "their data sources"],
             fill=FILE_FILL, stroke=FILE_STROKE, icon_color=FILE_ICON)
    for i in range(4):
        cy = 70 + i * 120
        pic.arrow([(290, cy), (356, 245 + (i - 1.5) * 30)])
    pic.arrow([(360 + w, 245), (666, 245)], "merged",
              ((360 + w + 670) / 2, 220))
    pic.text(155, 510, "prepared once by the beamline staff", 15,
             color=SUBTEXT)
    pic.save("components.svg",
             "Prepared components are selected and merged "
             "into the file layout")


if __name__ == "__main__":
    icons = load_icons(sys.argv[1] if len(sys.argv) > 1 else None)
    overview(icons)
    components(icons)
