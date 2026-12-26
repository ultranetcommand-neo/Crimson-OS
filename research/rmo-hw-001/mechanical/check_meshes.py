"""Validate ASCII/binary STL triangle edge multiplicities; convert to binary if requested."""
import collections, json, pathlib, re, struct, sys
base=pathlib.Path(__file__).parent
report={}
for p in sorted(base.glob("*.stl")):
    raw=p.read_bytes()
    tris=[]
    if len(raw)>=84 and len(raw)==84+50*struct.unpack_from("<I",raw,80)[0]:
        tris=[struct.unpack_from("<12fH",raw,i)[:12] for i in range(84,len(raw),50)]
    else:
        s=raw.decode("ascii")
        for m in re.finditer(r"facet normal\s+([^\n]+)\s+outer loop\s+vertex\s+([^\n]+)\s+vertex\s+([^\n]+)\s+vertex\s+([^\n]+)",s):
            tris.append(tuple(float(v) for g in m.groups() for v in g.split()))
        if "--binary" in sys.argv:
            p.write_bytes(b"RMO Rev A OpenSCAD".ljust(80,b"\0")+struct.pack("<I",len(tris))+b"".join(struct.pack("<12fH",*t,0) for t in tris))
            raw=p.read_bytes()
            tris=[struct.unpack_from("<12fH",raw,i)[:12] for i in range(84,len(raw),50)]
    assert tris, p
    edges=collections.Counter();vertices=[]
    for t in tris:
        a,b,c=[tuple(round(v,5) for v in t[i:i+3]) for i in (3,6,9)]
        assert len({a,b,c})==3,p
        vertices.extend((a,b,c))
        for x,y in ((a,b),(b,c),(c,a)):edges[tuple(sorted((x,y)))]+=1
    bad=sum(n!=2 for n in edges.values())
    assert bad==0,(p,bad)
    bounds=[[round(min(v[i] for v in vertices),4),round(max(v[i] for v in vertices),4)] for i in range(3)]
    report[p.name]={"triangles":len(tris),"edges_not_incident_to_two_triangles":bad,"bounds_mm":bounds}
print(json.dumps(report,indent=2))
