"""Independent expected topology checks on generated artifacts (stdlib; no hardware)."""
import json,csv,xml.etree.ElementTree as E, pathlib, zipfile,hashlib
d=pathlib.Path(__file__).parent
r=d/'hardware/ring'
t=E.parse(r/'checks/netlist.xml')
nets={n.get('name'): {(a.get('ref'),a.get('pin')) for a in n.findall('node')} for n in t.findall('./nets/net')}
for n in range(1,13):
    assert nets[f'/LED{n:02}_DRV']=={('U1',str(27-n if n<=6 else 13-n)),(f'R{n}','1')}
    assert nets[f'Net-(D{n}-A)']=={(f'R{n}','2'),(f'D{n}','2')}
    assert (f'D{n}','1') in nets['/GND']
assert nets['/VDD_3V3']=={('C1','1'),('C2','1'),('J1','2'),('R13','1'),('U1','9')}
assert nets['/GND']=={('C1','2'),('C2','2'),('J1','1'),('U1','10'),('U1','15'),('U1','16'),('U1','17')}|{(f'D{i}','1') for i in range(1,13)}
assert nets['/RESET_N']=={('R13','2'),('U1','18')}
assert nets['/SDA']=={('J1','3'),('U1','13')}
assert nets['/SCL']=={('J1','4'),('U1','12')}
assert len(t.findall('./components/comp'))==29
with (r/'fab/positions.csv').open() as f:
    rows=list(csv.DictReader(f))
    assert {x['Ref'] for x in rows}=={x.get('ref') for x in t.findall('./components/comp')}-{'J1'}
    assert all(x['Side']=='top' for x in rows)
drc=json.loads((r/'checks/drc.json').read_text())
for k in ['violations','unconnected_items','schematic_parity']: assert drc[k]==[]
assert 'ERC messages: 0  Errors 0  Warnings 0' in (r/'checks/erc.rpt').read_text()
with zipfile.ZipFile(r/'RMO_Ring_RevA_Fabrication.zip') as z:
    names={p.name for p in (r/'fab').iterdir() if p.name!='positions.csv'}
    assert set(z.namelist())==names
    assert all(z.read(p)==(r/'fab'/p).read_bytes() for p in names)
up=d/'hardware/sgi004_reference/SGI004_RevA_Fabrication.zip'
data=up.read_bytes()
assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='397ef05f1e9196d217f978a97ea24ba625804d13'
print('PASS: 12 LED drive paths, ground/power/reset/I2C nets, 29 components, 28 SMD placements, zero reported ERC/DRC/parity issues, fabrication ZIP member parity, SGI-004 frozen blob equality.')
