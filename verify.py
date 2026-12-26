"""Independent radial backward/forward sweep of every case using only Python's standard library."""
import cmath, json, math, csv
from pathlib import Path
out=Path(__file__).resolve().parent/'results'
d=json.loads((out/'study.json').read_text())
def zt(kva,percent,r):
    return complex(r,math.sqrt(percent**2-r**2))*10/kva # per unit on 1 MVA
def cable(length,area,sets=1,v=.6):
    return complex(18.51*(1+.00393*70)/area,.08)*length/1000/(sets*v*v)
def load(p,pf):
    return cmath.rect(p/pf,math.acos(pf))/1000
results=[]
for case in d['cases']:
    name=case['case']
    edges=[('GRID','MAIN',zt(case['T1_kVA'],5.75,.95)),('MAIN','MCC',cable(40,240,3)),
        ('MCC','P1',cable(65,120)),('MCC','P2',cable(80,120)),('MCC','P3',cable(95,120)),
        ('MCC','COMP',cable(50,25)),('MCC','FAN',cable(70,10)),('MAIN','AUX',cable(30,16)),
        ('AUX','LV',zt(case['T2_kVA'],4,1.7)),('LV','PANEL',cable(20,70,1,.208))]
    growth=1.3 if name in ('Growth','Combined','500 growth','Aux upgrade','Both upgrades') else 1
    pump=load(135/.95,.88)
    powers={'P1':pump,'P2':pump,'P3':pump if name in ('Overlap','Combined','Both upgrades') else 0,
        'COMP':load(24/.92,.85),'FAN':load(12/.90,.84),'PANEL':load(12,.95)+load(10.5,.93)}
    voltage={k:1+0j for k in ['GRID']+[b for a,b,z in edges]}
    for n in range(100):
        current={k:(growth*powers.get(k,0)/v).conjugate() for k,v in voltage.items()}
        if name=='Start P3':
            current['P3']=cmath.rect(6*.15/(.95*.88),-math.acos(.30))*voltage['P3']
        for a,b,z in reversed(edges): current[a]+=current[b]
        prior=voltage.copy()
        for a,b,z in edges: voltage[b]=voltage[a]-current[b]*z
        if max(abs(prior[k]-v) for k,v in voltage.items())<1e-12: break
    else: raise RuntimeError(name)
    err=max(abs(abs(voltage[row['bus']])-row['pu']) for row in d['buses'] if row['case']==name)
    dp=abs(current['GRID'].real*1000-case['source_kW'])
    if err>1e-6 or dp>.001: raise RuntimeError((name,err,dp))
    results.append([name,n+1,err,dp])
with (out/'crosscheck.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['case','iterations','peak_voltage_error_pu','source_error_kW']);w.writerows(results)
print('Independent verification passed:',len(results),'cases. Max bus voltage error',max(r[2] for r in results))
