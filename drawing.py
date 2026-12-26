"""Generate the same conceptual one-line as vector SVG and editable DXF geometry."""
from pathlib import Path
from html import escape
import ezdxf
from ezdxf.enums import TextEntityAlignment as Align
path=Path(__file__).resolve().parent/'drawings'
doc=ezdxf.new('R2010');doc.units=4
model=doc.modelspace()
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 740" role="img" aria-label="PS-01 pump station electrical single-line diagram"><rect width="1200" height="740" fill="white"/>']
colors={'WIRE':'#244869','BUS':'#007569','DEVICE':'#244869','TAG':'#172f46','NOTE':'#405870','FRAME':'#9cb5c5'}
for key,n in zip(colors,[5,3,5,7,7,8]):doc.layers.add(key,color=n)
def point(x,y):return (x/3,(740-y)/3)
def line(x,y,a,b,k='WIRE',w=2):
    model.add_line(point(x,y),point(a,b),dxfattribs=dict(layer=k,lineweight=50 if w>3 else 25))
    svg.append(f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{colors[k]}" stroke-width="{w}"/>')
def circle(x,y,r):
    model.add_circle(point(x,y),r/3,dxfattribs={'layer':'DEVICE'})
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="#244869" stroke-width="2" fill="none"/>')
def label(x,y,t,size=15,mid=False,k='TAG'):
    model.add_text(t,height=size*.69/3,dxfattribs={'layer':k}).set_placement(point(x,y),align=Align.MIDDLE_CENTER if mid else Align.MIDDLE_LEFT)
    align='middle' if mid else 'start'
    svg.append(f'<text x="{x}" y="{y+size*.34}" text-anchor="{align}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{600 if k=="TAG" else 400}" fill="{colors[k]}">{escape(t)}</text>')
def box(x,y,w,h,k='FRAME'):
    for a,b,c,d in [(x,y,x+w,y),(x,y+h,x+w,y+h),(x,y,x,y+h),(x+w,y,x+w,y+h)]:line(a,b,c,d,k,1.3)
def breaker(x,y):
    box(x-8,y-10,16,20,'DEVICE');line(x-7,y+9,x+7,y-9,'DEVICE',1.4)
def transformer(x,y):
    circle(x,y-10,16);circle(x,y+10,16)
box(12,12,1176,716);label(35,41,'PS-01    Pump station electrical distribution',22)
label(858,40,'SLD-01     /     REV A     /     STUDY ONLY',15)
line(12,65,1188,65,'FRAME',1)
label(34,98,'01    Incoming supply',17)
label(34,133,'Balanced three-phase, 60 Hz',15,False,'NOTE')
label(34,158,'Utility fault level: 100 to 250 MVA',15,False,'NOTE')
label(34,183,'T1 impedance: 5.75%',15,False,'NOTE')
x=435
line(x-38,94,x+38,94,'BUS',5);label(482,94,'GRID    25 kV')
line(x,94,x,115);breaker(x,125);label(465,125,'Q0    Primary protection')
line(x,135,x,151);transformer(x,177);label(468,175,'T1    750 kVA    25 / 0.6 kV')
line(x,203,x,215);breaker(x,225);label(465,225,'Q1    Main')
line(x,235,x,253);line(85,253,1090,253,'BUS',6)
label(840,229,'MAIN    600 V switchboard',16)
line(355,253,355,274);breaker(355,284);line(355,294,355,350);label(380,312,'F1    40 m    3 parallel sets')
line(55,350,762,350,'BUS',6);label(56,324,'MCC    600 V',17)
for i,(t,l,name,kw) in enumerate([('P1',65,'Duty pump',150),('P2',80,'Duty pump',150),('P3',95,'Standby pump',150),('COMP',50,'Compressor',30),('FAN',70,'Ventilation',15)]):
    x=108+i*150
    line(x,350,x,380);breaker(x,390);line(x,400,x,487)
    label(x+10,425,'F'+str(i+2),14);label(x+10,448,str(l)+' m',14,False,'NOTE')
    circle(x,510,23);label(x,510,'M',18,True);label(x,558,t,16,True)
    label(x,581,name,14,True,'NOTE');label(x,603,str(kw)+' kW',14,True)
x=958
line(x,253,x,280);breaker(x,290);line(x,300,x,349);label(x+22,320,'F7    30 m');label(x-17,335,'AUX',13,True)
transformer(x,375);label(998,365,'T2    45 kVA');label(998,389,'600 / 208 V')
line(x,401,x,427);line(866,427,1050,427,'BUS',5);label(1070,427,'LV   208 V',14)
line(x,427,x,446);breaker(x,456);line(x,466,x,512);label(980,488,'F8    20 m')
line(838,512,1108,512,'BUS',5);label(853,493,'PANEL',14)
for x,t in [(872,'LP    12 kW'),(1055,'PP    15 kW')]:
    line(x,512,x,550);box(x-62,550,124,37,'DEVICE');label(x,569,t,14,True)
label(960,608,'Balanced panel loads',14,True,'NOTE')
line(12,638,1188,638,'FRAME',1)
label(34,665,'Legend',15);breaker(117,665);label(137,665,'Protective device',14,False,'NOTE')
label(326,665,'Motor kW denotes rated shaft power. Feeder lengths are one way.',14,False,'NOTE')
label(34,698,'Concept only. Grounding, disconnects, branch details and device ratings require separate engineering. Do not use for construction.',14,False,'NOTE')
svg.append('</svg>')
(path/'SLD-01.svg').write_text(''.join(svg),encoding='utf8')
doc.set_modelspace_vport(275,center=(200,123));doc.saveas(path/'SLD-01.dxf')
audit=ezdxf.readfile(path/'SLD-01.dxf').audit()
assert not audit.errors and not audit.fixes
print(len(model),'DXF entities, clean round-trip audit')
