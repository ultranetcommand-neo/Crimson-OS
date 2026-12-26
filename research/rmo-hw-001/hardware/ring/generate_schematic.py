#!/usr/bin/env python3
"""Build RMO-RING Rev A KiCad schematic with installed KiCad 10 symbols."""
from pathlib import Path
import uuid,re
D=Path(__file__).resolve().parent
NS=uuid.UUID('cc998f79-9a17-4fa6-9b47-fb390027df1e')
def uid(s):return str(uuid.uuid5(NS,s))
root=uid('root')
def f(x):return f'{x:.4f}'.rstrip('0').rstrip('.') or '0'
def at(x,y):return f'{f(x)} {f(y)}'
def symdef(lib,name):
 raw=Path('/usr/share/kicad/symbols',lib+'.kicad_sym').read_text()
 start=raw.index(f'\n\t(symbol "{name}"\n')+2
 end=raw.index('\n\t)',start)+3
 return raw[start:end].replace(f'(symbol "{name}"',f'(symbol "{lib}:{name}"',1)
libs=[('Interface_Expansion','MCP23017x-x-SO'),('Device','R'),('Device','C'),('Device','LED'),('Connector','Conn_01x04_Pin'),('power','PWR_FLAG')]
out=[f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{root}") (paper "A3")',
 '(title_block (title "RMO-HW-001 | twelve-layer digital indicator ring") (date "2026-12-25") (rev "A") (company "Crimson OS research") (comment 1 "3.3 V ONLY | separate SGI-004 removable analog coupon"))',
 '(lib_symbols '+''.join(symdef(*x) for x in libs)+')']
def add(s):out.append(s)
def wire(x,y,a,b):
 if (x,y)!=(a,b):add(f'(wire (pts (xy {at(x,y)}) (xy {at(a,b)})) (stroke (width 0) (type default)) (uuid "{uid("wire"+at(x,y)+at(a,b))}"))')
def lab(n,x,y):
 add(f'(label "{n}" (at {at(x,y)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid("lab"+n+at(x,y))}"))')
def nc(x,y):add(f'(no_connect (at {at(x,y)}) (uuid "{uid("nc"+at(x,y))}"))')
def note(s,x,y,size=1.8):add(f'(text "{s}" (at {at(x,y)} 0) (effects (font (size {size} {size}) (bold yes)) (justify left)) (uuid "{uid("note"+s)}"))')
def symbol(lib,ref,val,fp,x,y,pins,angle=0,virtual=False,dx=3.81,dy=1.27):
 q=f'(symbol (lib_id "{lib}") (at {at(x,y)} {angle}) (unit 1) (in_bom {"no" if virtual else "yes"}) (on_board {"no" if virtual else "yes"}) (dnp no) (uuid "{uid(ref)}")'
 for key,value,X,Y,hide in [('Reference',ref,x+dx,y-dy,virtual),('Value',val,x+dx,y+dy,False),('Footprint',fp,x,y,True),('Datasheet','',x,y,True),('Description','',x,y,True)]:
  q+=f'(property "{key}" "{value}" (at {at(X,Y)} 0) (effects (font (size 1.27 1.27)) (justify left) {"(hide yes)" if hide else ""}))'
 for i in range(1,pins+1):q+=f'(pin "{i}" (uuid "{uid(ref+"pin"+str(i))}"))'
 add(q+f'(instances (project "RMO_Ring_RevA" (path "/{root}" (reference "{ref}") (unit 1)))))')
R='Resistor_SMD:R_0805_2012Metric';C='Capacitor_SMD:C_0805_2012Metric';LED='LED_SMD:LED_0805_2012Metric';J='Connector_JST:JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical'
# IC, global net labels local to one sheet
x,y=60.96,60.96
symbol('Interface_Expansion:MCP23017x-x-SO','U1','MCP23017-E/SO','Package_SO:SOIC-28W_7.5x17.9mm_P1.27mm',x,y,28,dx=0,dy=22.86)
# pins sourced directly from installed symbol. Address straps low; reset pulled up.
s=symdef(*libs[0])
pinnets={9:'VDD_3V3',10:'GND',12:'SCL',13:'SDA',15:'GND',16:'GND',17:'GND',18:'RESET_N'}
for n in range(1,13):pinnets[(27-n) if n<=6 else (13-n)]=f'LED{n:02}_DRV'
for a,b,name,p in re.findall(r'\(pin ([^\n]+)\n\s*\(at ([^)]*)\).*?\(name "([^"]*)"\s*\(effects.*?\(number "([^"]*)"',s,re.S):
 p=int(p); px,py,ang=map(float,b.split())
 X,Y=x+px,y-py
 if p not in pinnets:
  if p not in (11,14):nc(X,Y)
  continue
 if px: end=(X+(7.62 if px>0 else -7.62),Y)
 else:end=(X,Y+(5.08 if py<0 else -5.08))
 wire(X,Y,*end);lab(pinnets[p],*end)
# Power flags at connector input; external supply, not an onboard regulator.
for i,net in enumerate(['VDD_3V3','GND']):
 X=30.48+i*25.4;Y=114.3
 symbol('power:PWR_FLAG',f'#FLG0{i+1:02}','PWR_FLAG','',X,Y,1,virtual=True)
 wire(X,Y,X,Y+5.08);lab(net,X,Y+5.08)
symbol('Connector:Conn_01x04_Pin','J1','3V3 I2C',J,30.48,147.32,4)
for i,net in enumerate(['GND','VDD_3V3','SDA','SCL']):
 X=35.56;Y=147.32+(i-1)*2.54
 wire(X,Y,X+7.62,Y);lab(net,X+7.62,Y)
for i,val in [(1,'100nF'),(2,'4.7uF')]:
 X=25.4+i*25.4;Y=180.34
 symbol('Device:C',f'C{i}',val,C,X,Y,2)
 wire(X,Y-3.81,X,Y-7.62);lab('VDD_3V3',X,Y-7.62)
 wire(X,Y+3.81,X,Y+7.62);lab('GND',X,Y+7.62)
X=50.8;Y=208.28
symbol('Device:R','R13','10k',R,X,Y,2)
wire(X,Y-3.81,X,Y-7.62);lab('VDD_3V3',X,Y-7.62)
wire(X,Y+3.81,X,Y+7.62);lab('RESET_N',X,Y+7.62)
for n in range(1,13):
 i=n-1; X=139.7+(i%4)*63.5; Y=25.4+(i//4)*60.96
 note(f'LAYER {n:02}',X-10.16,Y-8.89)
 symbol('Device:R',f'R{n}','1k',R,X,Y+7.62,2)
 symbol('Device:LED',f'D{n}','RED',LED,X,Y+22.86,2,90)
 wire(X,Y+3.81,X,Y);lab(f'LED{n:02}_DRV',X,Y)
 wire(X,Y+11.43,X,Y+19.05)
 wire(X,Y+26.67,X,Y+30.48);lab('GND',X,Y+30.48)
# Separate layout ground labels. Host provides I2C pullups.
note('HOST: 3.3 V only; address 0x20; pullups on host; outputs default inputs',127,215.9,1.5)
note('Layer positions correspond to firmware mapping; no analog or authority assertion',127,226.06,1.5)
add('(sheet_instances (path "/" (page "1"))) (embedded_fonts no))')
if __name__=='__main__':(D/'RMO_Ring_RevA.kicad_sch').write_text('\n'.join(out)+'\n')
