"""Regenerate the self-contained report from the supplied study outputs."""
from pathlib import Path
import json,csv,math
P=Path(__file__).resolve().parent
d=json.loads((P/'results/study.json').read_text())
def table(header,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+t+'</th>' for t in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def curve():
    x=lambda i:60+605*math.log10(i/300)/math.log10(12000/300)
    y=lambda t:216-190*math.log10(t/.1)/2
    lines=['<svg viewBox="0 0 700 260" role="img" aria-label="Inverse-time relay curves on logarithmic axes. The main relay operates later than the branch relay.">']
    w=d['window'];a,b=x(w[0]['A']),x(w[-1]['A'])
    lines.append(f'<rect x="{a}" width="{b-a}" y="26" height="190" fill="#fde4c5"/>')
    for v in [.1,.2,.5,1,2,5,10]:
        lines.append(f'<path stroke="#c5d5da" d="M60 {y(v)}H665"/><text x="49" y="{y(v)+4}" text-anchor="end">{v}</text>')
    for v in [300,500,1000,2000,4000,8000,12000]:
        lines.append(f'<path stroke="#ccd8df" d="M{x(v)} 26V216"/><text x="{x(v)}" y="233" text-anchor="middle">{v:,}</text>')
    for val,color in [('main_s','#365b9e'),('branch_s','#008074')]:
        pts=' '.join(f"{x(i['A']):.1f},{y(i[val]):.1f}" for i in d['timing'] if 300<=i['A']<=12000 and i[val] and i[val]<10)
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{pts}"/>')
    return ''.join(lines)+'<text x="19" y="15">Time (s)</text><text x="390" y="15" fill="#365b9e">Main</text><text x="455" y="15" fill="#008074">Branch</text><text x="550" y="15" fill="#985213">P3 fault range</text><text x="350" y="256" text-anchor="middle">600 V side current (A)</text></svg>'
cases=table('Case|T1 / T2 kVA|Grid kVA|Loss kW|T1 load|T2 load|Low bus|Min. pu',[
    [r['case'],f"{r['T1_kVA']} / {r['T2_kVA']}",f"{r['source_kVA']:,.1f}",f"{r['loss_kW']:.2f}",f"{r['T1_pct']:.1f}%",f"{r['T2_pct']:.1f}%",r['worst_bus'],f"{r['min_pu']:.4f}"] for r in d['cases']])
feeds=table('Feeder|Destination|Length|Sets × mm²|Peak A|Trial A|Drop %|Margin A',[[r['id'],r['end'],str(r['m'])+' m',f"{r['sets']} × {r['mm2']}",f"{r['current_A']:.1f}",r['limit_A'],f"{r['drop_pct_nominal']:.2f}",f"{r['limit_A']-r['current_A']:.1f}"] for r in d['feeders'] if r['case']=='Combined'])
faults=table('Bus|Min kA|Max kA|Larger T2, max kA|Larger T1 and T2, max kA',[[r['bus'],f"{r['min_kA']:.2f}",f"{r['max_kA']:.2f}"]+[f"{q['max_kA']:.2f}" for q in d['alternative'] if q['bus']==r['bus']] for r in d['faults']])
bom=table('Baseline item|Quantity|Unit|CAD per unit|Subtotal (CAD)',[[r['item'],r['qty'],r['unit'],f"{r['CAD_each']:,}",f"{r['CAD_total']:,}"] for r in d['materials']])
html=(P/'template.html').read_text(encoding='utf8')
for tag,val in dict(CASES=cases,FEEDS=feeds,FAULTS=faults,BOM=bom,CURVE=curve(),DRAWING=(P/'drawings/SLD-01.svg').read_text(encoding='utf8'),DATA=json.dumps({k:d[k] for k in ['cases','buses']}),TOTAL=f"{d['costs']:,}").items():
    html=html.replace('@@'+tag+'@@',val)
(P/'docs/index.html').write_text(html,encoding='utf8')
