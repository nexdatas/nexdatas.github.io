#!/bin/sh
# Renders the scan workflow diagrams of the documentation as SVG files.
# Requires python3 with matplotlib and the DejaVu Sans font.
set -e
cd "$(dirname "$0")"
for name in bliss-h5map-flow sardana-blissdata-h5map-flow \
            sardana-xml-config-flow sardana-xml-redis-flow \
            null-backend-flow; do
    python3 "$(echo "$name" | tr - _).py" "$name" svg
done
