#!/usr/bin/env python3
"""Create the 80-mm RMO status ring from the schematic netlist."""
import math, pathlib, xml.etree.ElementTree as ET
import pcbnew as p
from generate_schematic import root
D=pathlib.Path(__file__).resolve().parent; B=p.BOARD();B.SetCopperLayerCount(2)
tb=B.GetTitleBlock();tb.SetTitle('RMO-HW-001 status ring');tb.SetDate('2026-12-25');tb.SetRevision('A');tb.SetCompany('Crimson OS research');B.SetTitleBlock(tb)
def q(x,y):return p.VECTOR2I(p.FromMM(100+x),p.FromMM(100+y))
def dim(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def polar(t,r):return q(r*math.cos(math.radians(t)),r*math.sin(math.radians(t)))
netlist=ET.parse(D/'checks/netlist.xml');nets={};pinmap={}
for n in netlist.findall('./nets/net'):
 name=n.get('name');nets[name]=p.NETINFO_ITEM(B,name);B.Add(nets[name])
 for a in n.findall('node'):pinmap[(a.get('ref'),a.get('pin'))]=nets[name]
components={c.get('ref'):c for c in netlist.findall('./components/comp')}
pads={}
def place(ref,point,angle=0):
 c=components[ref];lib,name=c.findtext('footprint').split(':')
 f=p.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',name)
 f.SetFPIDAsString(lib+':'+name);f.SetReference(ref);f.SetValue(c.findtext('value'));f.SetPosition(point);f.SetOrientationDegrees(angle)
 path=p.KIID_PATH();path.push_back(p.KIID(root));path.push_back(p.KIID(c.findtext('tstamps')));f.SetPath(path)
 f.Reference().SetVisible(False);f.Value().SetVisible(False);B.Add(f)
 for a in f.Pads():
  key=(ref,a.GetNumber());a.SetNet(pinmap[key]);pads[key]=a.GetPosition()
 return f
def pad(ref,n):return pads[ref,str(n)]
def tr(a,b,name,layer=p.F_Cu,w=.3):
 if a==b:return
 t=p.PCB_TRACK(B);t.SetStart(a);t.SetEnd(b);t.SetWidth(p.FromMM(w));t.SetLayer(layer);t.SetNet(nets[name]);B.Add(t)
def route(name,points,layer=p.F_Cu,w=.3):
 for a,b in zip(points,points[1:]):tr(a,b,name,layer,w)
def via(loc,name):
 v=p.PCB_VIA(B);v.SetPosition(loc);v.SetWidth(p.FromMM(.65));v.SetDrill(p.FromMM(.3));v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[name]);B.Add(v)
def stub(name,a,v):tr(a,v,name);via(v,name)
def silk(s,point,angle=0,size=1):
 t=p.PCB_TEXT(B);t.SetText(s);t.SetPosition(point);t.SetTextSize(dim(size,size));t.SetTextThickness(p.FromMM(.13));t.SetTextAngleDegrees(angle);t.SetLayer(p.F_SilkS);B.Add(t)
def readable(a):return (a+90)%180-90
place('U1',q(0,0));silk('U1',q(0,-10),0,.85)
for n in range(1,13):
 t=-75+30*(n-1)
 # cathode faces outward; anode inward
 place(f'R{n}',polar(t,29),-t)
 place(f'D{n}',polar(t,34),180-t)
 pin=27-n if n<=6 else 13-n
 source=pad('U1',pin)
 sign=1 if n<=6 else -1
 fan=p.VECTOR2I(q(sign*[8,12,16,16,16,11,11,16,16,16,12,8][n-1],0).x,source.y)
 route(f'/LED{n:02}_DRV',[source,fan,pad(f'R{n}',1)],w=.3)
 route(f'Net-(D{n}-A)',[pad(f'R{n}',2),pad(f'D{n}',2)])
 stub('/GND',pad(f'D{n}',1),polar(t,36.1))
 silk(f'{n:02}',polar(t,38),readable(-t-90),1.1)
 silk(f'R{n}',polar(t+4.8,29),readable(-t),.8)
# Power and address
place('C1',q(-7.8,1.4),180);silk('C1',q(-8.7,-.4),0,.8)
route('/VDD_3V3',[pad('U1',9),q(-6.4,1.905),pad('C1',1)])
vdd1=q(-6.65,1.905);via(vdd1,'/VDD_3V3')
stub('/GND',pad('C1',2),q(-8.75,3.6))
stub('/GND',pad('U1',10),q(-6.35,3.175))
route('/GND',[pad('U1',15),q(6.35,8.255),q(6.35,6.985),q(6.35,5.715),pad('U1',17)])
tr(pad('U1',16),q(6.35,6.985),'/GND');via(q(6.35,8.255),'/GND')
place('R13',q(7.8,4.445),180);silk('R13',q(7.8,6.1),0,.8)
tr(pad('U1',18),pad('R13',2),'/RESET_N')
rstv=q(9.7,4.445);stub('/VDD_3V3',pad('R13',1),rstv)
# Header: JST PH GND, 3V3, SDA, SCL. All drive-side pullups externally to 3V3 only.
place('J1',q(-3,22),0);silk('J1 I2C',q(0,26),0,1)
place('C2',q(-5.5,17),0);silk('C2',q(-5.5,18.8),0,.8)
c2v=q(-7.0,17);stub('/VDD_3V3',pad('C2',1),c2v)
stub('/GND',pad('C2',2),q(-3.4,17))
# B.Cu routing for power and I2C below the central fanout. Bottom ground pour.
route('/VDD_3V3',[vdd1,q(-10.4,1.905),q(-10.4,17),c2v,q(-7.0,19),q(-1,19),pad('J1',2)],p.B_Cu,.4)
route('/VDD_3V3',[vdd1,q(-6.65,-11),q(9.7,-11),rstv],p.B_Cu,.4)
sclv=q(-6.4,5.715);sdav=q(-6.4,6.985)
stub('/SCL',pad('U1',12),sclv);stub('/SDA',pad('U1',13),sdav)
route('/SCL',[sclv,q(3,5.715),pad('J1',4)],p.B_Cu)
route('/SDA',[sdav,q(1,6.985),pad('J1',3)],p.B_Cu)
silk('RMO | 12 LAYERS',q(0,-20),0,1.25)
silk('REV A | 3V3 ONLY',q(0,-22),0,.9)
silk('G 3V D C',q(0,19.3),0,.8)
# 80 mm circular profile, no screw holes; nonconductive edge retention.
s=p.PCB_SHAPE(B);s.SetShape(p.SHAPE_T_CIRCLE);s.SetCenter(q(0,0));s.SetEnd(q(40,0));s.SetWidth(p.FromMM(.05));s.SetLayer(p.Edge_Cuts);B.Add(s)
z=p.ZONE(B);z.SetLayer(p.B_Cu);z.SetNet(nets['/GND']);z.SetLocalClearance(p.FromMM(.25));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.25));o=z.Outline();o.NewOutline()
for i in range(360):
 a=polar(i,39.5);o.Append(a.x,a.y)
B.Add(z)
p.SaveBoard(str(D/'RMO_Ring_RevA.kicad_pcb'),B)
print('footprints',len(list(B.GetFootprints())),'tracks/vias',len(list(B.GetTracks())))
