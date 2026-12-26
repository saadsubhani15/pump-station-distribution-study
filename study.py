"""PS-01. Educational 60 Hz balanced model. All equipment data are hypothetical.
Run from any directory. Outputs are overwritten only in this project's results folder.
"""
from pathlib import Path
import math as m
import csv
import json
import copy
import pandapower as pp
from pandapower.shortcircuit import calc_sc

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
def table(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf8') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

# tag, nominal shaft kW (electrical for panels), fraction, efficiency, lagging PF
loads=[(x,150,.90,.95,.88) for x in ['P1','P2','P3']]+[
    ('COMP',30,.8,.92,.85),('FAN',15,.8,.90,.84),('LP',12,1,1,.95),('PP',15,.70,1,.93)]
# One-way length, phase cross-section per run, sets in parallel, assumed usable amps per set, CAD per route metre per three-phase set
routes=[('F1','MAIN','MCC',40,240,3,300,155),('F2','MCC','P1',65,120,1,225,94),
    ('F3','MCC','P2',80,120,1,225,94),('F4','MCC','P3',95,120,1,225,94),
    ('F5','MCC','COMP',50,25,1,75,28),('F6','MCC','FAN',70,10,1,42,15),
    ('F7','MAIN','AUX',30,16,1,60,22),('F8','LV','PANEL',20,70,1,165,74)]
def power(rating,fraction,eta,pf):
    p=rating*fraction/eta
    return complex(p,p*m.tan(m.acos(pf)))
def schedule(n=2,scale=1):
    return {tag:power(*params)*scale*(i<n if i<3 else 1) for i,(tag,*params) in enumerate(loads)}
def build(n=2,scale=1,rating=750,start=False,aux=45):
    net=pp.create_empty_network(f_hz=60,sn_mva=1)
    kv={'GRID':25,'MAIN':.6,'MCC':.6,'P1':.6,'P2':.6,'P3':.6,'COMP':.6,'FAN':.6,'AUX':.6,'LV':.208,'PANEL':.208}
    b={x:pp.create_bus(net,vn_kv=v,name=x) for x,v in kv.items()}
    pp.create_ext_grid(net,b['GRID'],vm_pu=1,s_sc_max_mva=250,s_sc_min_mva=100,rx_max=.1,rx_min=.15)
    for tag,h,l,kva,z,r in [('T1','GRID','MAIN',rating,5.75,.95),('T2','AUX','LV',aux,4,1.7)]:
        pp.create_transformer_from_parameters(net,b[h],b[l],sn_mva=kva/1000,vn_hv_kv=kv[h],vn_lv_kv=kv[l],
             vk_percent=z,vkr_percent=r,pfe_kw=0,i0_percent=0,shift_degree=0,name=tag)
    for tag,h,l,length,mm,sets,amp,rate in routes:
        pp.create_line_from_parameters(net,b[h],b[l],length_km=length/1000,r_ohm_per_km=18.51/mm,
            x_ohm_per_km=.08,c_nf_per_km=0,max_i_ka=amp/1000,parallel=sets,name=tag,
            alpha=.00393,temperature_degree_celsius=90,endtemp_degree=90)
    for tag,s in schedule(n,scale).items():
        if start and tag=='P3':
            # Locked-rotor sensitivity only. Six times estimated rated current, 0.30 PF at rated voltage.
            k=6*150/(.95*.88)
            s=complex(.30,m.sqrt(1-.30**2))*k
        pp.create_load(net,b['PANEL' if tag in ['PP','LP'] else tag],p_mw=s.real/1000,q_mvar=s.imag/1000,
                       name=tag,const_z_p_percent=100 if start and tag=='P3' else 0,
                       const_z_q_percent=100 if start and tag=='P3' else 0)
    return net,b

def run():
    scenarios=[('Duty',2,1,750,False),('Growth',2,1.30,750,False),('Overlap',3,1,750,False),
               ('Combined',3,1.30,750,False),('Start P3',2,1,750,True),('500 duty',2,1,500,False),('500 growth',2,1.3,500,False),
               ('Aux upgrade',2,1.3,750,False),('Both upgrades',3,1.3,1000,False)]
    summary=[]; buses=[]; feeders=[]; checks=[]
    def check(label,passed):
        if not passed: raise AssertionError(label)
        checks.append(label)
    for mode,n,scale,rating,start in scenarios:
        aux=75 if mode in ['Aux upgrade','Both upgrades'] else 45
        net,b=build(n,scale,rating,start,aux)
        pp.runpp(net,algorithm='nr',numba=False,calculate_voltage_angles=True,init='flat',
                 consider_line_temperature=True,trafo_loading='current',tolerance_mva=1e-10,max_iteration=50)
        check(mode+' converged',net.converged)
        src=net.res_ext_grid.iloc[0]
        p=src.p_mw*1000; q=src.q_mvar*1000
        loss=(net.res_trafo.pl_mw.sum()+net.res_line.pl_mw.sum())*1000
        check(mode+' real power balance within 0.01 W',abs(p-loss-1000*net.res_load.p_mw.sum())<1e-5)
        check(mode+' reactive power balance within 0.01 var',abs(q-(net.res_line.ql_mvar.sum()+net.res_trafo.ql_mvar.sum()+net.res_load.q_mvar.sum())*1000)<1e-5)
        s=sum(schedule(n,scale).values())
        if not start: check(mode+' matches scheduled kW',abs(p-loss-s.real)<1e-5)
        for bus,i in b.items():
            v=net.res_bus.loc[i,'vm_pu']
            buses.append(dict(case=mode,bus=bus,pu=v,volts_LL=1000*v*net.bus.vn_kv[i]))
        for i,(tag,h,l,length,mm,sets,amp,rate) in enumerate(routes):
            row=net.res_line.loc[i]
            u=net.res_bus.vm_pu[b[h]];v=net.res_bus.vm_pu[b[l]]
            feeders.append(dict(case=mode,id=tag,origin=h,end=l,m=length,mm2=mm,sets=sets,limit_A=amp*sets,
              current_A=row.i_ka*1000,usage_pct=row.loading_percent,drop_pct_nominal=(u-v)*100,loss_kW=row.pl_mw*1000))
        vm=net.res_bus.vm_pu
        summary.append(dict(case=mode,T1_kVA=rating,T2_kVA=aux,scheduled_kVA=None if start else abs(s),source_kW=p,source_kvar=q,
          source_kVA=m.hypot(p,q),loss_kW=loss,T1_pct=net.res_trafo.loading_percent[0],T2_pct=net.res_trafo.loading_percent[1],
          worst_bus=net.bus.name[vm.idxmin()],min_pu=min(vm),max_feeder_pct=max(net.res_line.loading_percent)))
    # Engineering screen for the chosen baseline. Reference current limits are assumed study inputs.
    sizing=[]
    for tag,h,l,length,mm,sets,amp,rate in routes:
        row=max([r for r in feeders if r['id']==tag and r['case'] in ['Duty','Overlap','Growth','Combined']],key=lambda r:r['current_A'])
        sizing.append(dict(id=tag,case=row['case'],max_A=row['current_A'],minimum_sets_current_only=m.ceil(row['current_A']/amp),
                           proposed_sets=sets,mm2=mm,assumed_A_per_set=amp,margin_A=amp*sets-row['current_A'],
                           branch_drop_pct=row['drop_pct_nominal'],under_2_pct=bool(row['drop_pct_nominal']<2)))
    table('sizing',sizing)
    table('cases',summary);table('voltages',buses);table('feeders',feeders)
    table('loads',[dict(id=t,kW_rating=a,load_fraction=d,efficiency=e,power_factor=pf,operating=int(i!=2),kW=schedule()[t].real,kvar=schedule()[t].imag) for i,(t,a,d,e,pf) in enumerate(loads)])
    for n,ref in [(2,393.070847555492),(3,554.55401524468)]:
        check(str(n)+' pump Excel match',abs(abs(sum(schedule(n).values()))-ref)<1e-7)
    # Initial symmetrical RMS currents. Positive sequence only, no motor backfeed.
    net,b=build(); faults={name:dict(bus=name) for name in b}
    for case in ['max','min']:
        faultnet=copy.deepcopy(net)
        calc_sc(faultnet,case=case,fault='3ph',lv_tol_percent=10,ip=False,ith=False,branch_results=False)
        for name,i in b.items(): faults[name][case+'_kA']=float(faultnet.res_bus_sc.ikss_ka[i])
    faultlist=list(faults.values());table('faults',faultlist)
    alternative=[]
    for a,t2 in [(750,75),(1000,75)]:
        nf,bf=build(rating=a,aux=t2)
        calc_sc(nf,case='max',fault='3ph',lv_tol_percent=10)
        for bus,i in bf.items():
            alternative.append(dict(T1=a,T2=t2,bus=bus,max_kA=nf.res_bus_sc.ikss_ka[i]))
    table('upgrade_faults',alternative)
    check('Source maximum fault matches 250 MVA',abs(faults['GRID']['max_kA']-250/(25*m.sqrt(3)))<1e-5)
    check('Fault envelope ordered',all(0<x['min_kA']<=x['max_kA'] for x in faultlist))
    check('P3 has less available current than MCC',faults['P3']['max_kA']<faults['MCC']['max_kA'])
    # Fictional normal inverse relays on the 600 V side. No actual settings are prescribed.
    def t(i,ip,tms): return .14*tms/((i/ip)**.02-1) if i>ip else None
    curves=[]
    for i in sorted(set([int(260*1.025**j) for j in range(165)]+[1000,2000,4000,6000]+
                         [round(faults['P3'][k+'_kA']*1000) for k in ['min','max']])):
        down=t(i,250,.10); up=t(i,900,.25)
        curves.append(dict(A=i,branch_s=down,main_s=up,gap_s=up-down if up else None))
    table('timing',curves)
    limits=[round(faults['P3'][k+'_kA']*1000) for k in ['min','max']]
    window=[r for r in curves if limits[0]<=r['A']<=limits[1]]
    check('Both elements pick up for the P3 fault range',all(r['main_s'] for r in window))
    # Rounded allowances in CAD, not quotes. Each feeder set includes 3 phase conductors.
    items=[('T1',1,'unit',46000),('T2',1,'unit',5200),('MV incoming assembly',1,'assembly',32000),
      ('600 V switchboard',1,'assembly',25500),('MCC with motor starters',1,'assembly',49000),('208 V panel',1,'unit',4500)]
    items.extend((x,n*l,'set-m',rate) for x,h,k,l,a,n,i,rate in routes)
    bom=[dict(item=x,qty=n,unit=u,CAD_each=rate,CAD_total=n*rate) for x,n,u,rate in items]
    table('materials',bom)
    costs=sum(r['CAD_total'] for r in bom)
    check('One result for every branch in every case',len(feeders)==len(routes)*len(scenarios))
    data=dict(alternative=alternative,sizing=sizing,cases=summary,feeders=feeders,buses=buses,faults=faultlist,materials=bom,costs=costs,
      timing=curves,window=window,checks=checks,version=pp.__version__)
    (OUT/'study.json').write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf8')
    print(len(checks),'checks passed. Results in',OUT)
if __name__=='__main__': run()
