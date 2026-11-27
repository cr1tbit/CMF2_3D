#!/usr/bin/env bash
# Build the CMF Phone 2 Pro model without showing any window:
# geometry + colors + TechDraw sheets + STEP + DXF + PDF/SVG sheets + preview PNGs.
# FreeCAD's GUI module runs on Qt's offscreen platform and exits when done.
set -uo pipefail
cd "$(dirname "$0")"
log=$(mktemp)
CMF_BATCH=1 QT_QPA_PLATFORM=offscreen timeout 120 freecad build_cmf_phone2pro.py >"$log" 2>&1
rc=$?
# show our own output, hide FreeCAD/Qt/OCC noise
grep -avE '^\s*$|%\)|^\[|Statistics|\*\*\*|GL context|QOpenGL|This plugin|imageFromFramebuffer|^FreeCAD |^\(C\)|LGPL|Importing' "$log"
rm -rf __pycache__ ./*.FCBak
if [ $rc -eq 124 ]; then
  echo "BUILD FAILED: FreeCAD timed out (hung). Full log: $log" >&2; exit 1
elif [ $rc -ne 0 ] || ! grep -aq '^saved' "$log"; then
  echo "BUILD FAILED (exit $rc). Full log: $log" >&2; exit 1
fi
rm -f "$log"
echo "BUILD OK"
