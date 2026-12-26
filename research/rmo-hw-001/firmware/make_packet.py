"""Prepare an offline note; does not deploy it, sign it, or access the OS."""
import argparse,json
from pathlib import Path
from rmo_core import parse_packet
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--note",action="append",required=True,help="Non-sensitive ASCII note <=84 chars; repeat up to 12 times.")
p.add_argument("--out",type=Path,required=True)
a=p.parse_args()
raw=json.dumps({"schema":"crimson.rmo.demo.v1","mode":"UNVERIFIED_LOCAL_NOTE","directives":a.note},ensure_ascii=True)
parse_packet(raw)
with a.out.open("x",encoding="ascii") as f:f.write(raw+"\n")
print("Created unsigned local note. Copy manually to CIRCUITPY/remnant.json only in lab; no authority.")
