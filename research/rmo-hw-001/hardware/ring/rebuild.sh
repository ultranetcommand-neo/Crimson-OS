#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p checks fab drawings
python3 generate_schematic.py
kicad-cli sch export netlist --format kicadxml -o checks/netlist.xml RMO_Ring_RevA.kicad_sch
kicad-cli sch erc --exit-code-violations -o checks/erc.rpt RMO_Ring_RevA.kicad_sch
/usr/bin/python3 generate_board.py
kicad-cli pcb drc --severity-all --format json --refill-zones --save-board --schematic-parity --exit-code-violations -o checks/drc.json RMO_Ring_RevA.kicad_pcb
kicad-cli pcb export gerbers -o fab/ --layers F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask RMO_Ring_RevA.kicad_pcb
kicad-cli pcb export drill --output fab/ --format excellon --excellon-separate-th RMO_Ring_RevA.kicad_pcb
kicad-cli pcb export pos --output fab/positions.csv --format csv --side front --units mm --smd-only RMO_Ring_RevA.kicad_pcb
kicad-cli pcb export svg --output drawings/ring.svg --layers F.Cu,F.Silkscreen,Edge.Cuts --mode-single --fit-page-to-board RMO_Ring_RevA.kicad_pcb
kicad-cli sch export pdf --output drawings/schematic.pdf RMO_Ring_RevA.kicad_sch
python3 - <<'PY'
from pathlib import Path
import zipfile
with zipfile.ZipFile('RMO_Ring_RevA_Fabrication.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(Path('fab').glob('*')):
  if p.name!='positions.csv':z.write(p,p.name)
PY
