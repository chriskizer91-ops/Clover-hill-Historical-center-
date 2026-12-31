#!/bin/sh
# draws the nine shots of today one after the other. Can be stopped and started again: pictures that are there are kept.
cd "$(dirname "$0")"
for s in ${*:-dawn whoNow follow tower hairs paper close blades noise}; do python3 draw --plan ../plan.json --shot $s --out ../out/film --threads ${T:-4} || echo "STOPPED at $s"; done
echo ALL DONE
