# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""2023 observations, sharp marginal overlap bounds and a conditional annual service budget."""
from collections import defaultdict
from math import isfinite
from statistics import median
from chain import METRICS
from dispatch import Problem, GRAINS
import numpy as np
def wdi(r,k,year='2023'):return r['wdi'].get(k,{}).get(year)
def last(r,k):
    a=r['wdi'].get(k,{})
    y=max((i for i in a if i<='2023'),default=None)
    return [a.get(y),y]
def employed(r):
    n,u=wdi(r,'SL.TLF.TOTL.IN'),wdi(r,'SL.UEM.TOTL.ZS')
    return n*(1-u/100) if n!=None and u!=None else None
def overlap(r,zone='',basic=False):
    vals=[wdi(r,k+zone+'.ZS') for k in ('EG.ELC.ACCS','EG.CFT.ACCS','SH.H2O.BASW' if basic else 'SH.H2O.SMDW')]
    a=[min(1,max(0,v/100)) for v in vals if v!=None]
    return dict(values=vals,lower=max(0,sum(a)-2),upper=min(a,default=1),complete=len(a)==3)
def observations(db,basic=False):
    ans={};world=defaultdict(float);exceptions=[];covered=defaultdict(float)
    for iso,r in db['regions'].items():
        pop=r['population']
        if not pop:exceptions.append([iso,r['status']]);continue
        z=overlap(r,basic=basic);rural=overlap(r,'.RU',basic);urban=overlap(r,'.UR',basic)
        food=r['fbs'].get('2023',{});base=food.get('2901',{})
        hours=r['lab'].get('hours')
        distance=r['geo']['groups']
        entry=dict(iso=iso,name=r['name'],pop=pop,joint=z,rural=rural,urban=urban,ruralPct=wdi(r,'SP.RUR.TOTL.ZS'),
            groups=distance,workers=employed(r),labor=r['lab'],kcal=base.get('kcal'),protein=base.get('protein'),
            electricity=r['energy'].get('2023',{}).get('electricity_demand'),internet=wdi(r,'IT.NET.USER.ZS'),
            poorDiet=wdi(r,'SN.ITK.MSFI.ZS'),hours=hours['value'] if hours and hours['year']==2023 else None)
        ans[iso]=entry
        world['population']+=pop
        world['jointMin']+=pop*z['lower'];world['jointMax']+=pop*z['upper']
        if z['complete']:
            world['completePop']+=pop;world['completeN']+=1
            world['completeMin']+=z['lower']*pop;world['completeMax']+=z['upper']*pop
            world['independence']+=np.prod(z['values'])*pop/1e6
        for x in distance:
            world['cells']+=x['cells'];world['bin'+str(x['bin'])]+=x['pop']
        for k in ('workers','kcal','protein','electricity','internet','poorDiet','hours'):
            if entry[k]!=None:covered[k]+=pop
        for k in ['SH.H2O.SMDW.ZS','EG.ELC.ACCS.ZS','EG.CFT.ACCS.ZS','SH_UHC_SCI','SH.MED.BEDS.ZS','SG.TIM.UWRK.FE','SG.TIM.UWRK.MA','EN.POP.SLUM.UR.ZS']:
            v=wdi(r,k)
            if v!=None:
                covered[k]+=pop
                if k in ('SH.H2O.SMDW.ZS','EG.ELC.ACCS.ZS','EG.CFT.ACCS.ZS'):world[k]=world.get(k,0)+pop*(100-v)/100
        for k in ['informal','wage']:
            if r['lab'].get(k,{}).get('year')==2023:covered[k]+=pop
    quantiles={}
    for key in ['kcal','protein','hours','internet','poorDiet']:
        values=sorted((a[key],a['pop'],iso) for iso,a in ans.items() if a[key]!=None)
        cum=np.cumsum([v[1] for v in values])
        quantiles[key]=[values[np.searchsorted(cum,p*cum[-1])][0] for p in [.1,.5,.9]]
    return dict(regions=ans,world=dict(world),missing={k:world['population']-v for k,v in covered.items()},quantiles=quantiles,exceptions=exceptions)

# Quantity per resident-year. A physical trial specification, no nutritional or clinical claims.
PARAM={'area':25.,'water':100.,'power':600.,'links':10.,'visits':4.,'bed':1.,'travel':3500.,'clothes':7.,'school':1.,'meal':2.4,'care':8.,'heat':.095,'cold':.07,'houseLife':50.}
FOOD={'WHEAT_MILL':55,'RICE_MILL':50,'FIELD_GRAINS_RAINFED':22,'PULSES_FARM':22,'VEG_OIL_MILL':14,
      'FIELD_VEGETABLES':120,'ORCHARD':75,'DAIRY_PROCESSING':65,'POULTRY_DRESSING_V41':17,'POULTRY_EGG_FARM':12,'CANE_SUGAR_MILL':10}
CATS={'WHEAT_MILL':('2511',.76),'RICE_MILL':('2807',.67),'FIELD_GRAINS_RAINFED':('2514',1.),'PULSES_FARM':('2911',1.),'VEG_OIL_MILL':('2914',1.),'FIELD_VEGETABLES':('2918',1.),'ORCHARD':('2919',1.),'DAIRY_PROCESSING':('2948',1.),'POULTRY_DRESSING_V41':('2734',1.),'POULTRY_EGG_FARM':('2949',1.),'CANE_SUGAR_MILL':('2542',1.)}
def standard(db,level,reference,overrides):
    p=dict(PARAM);diet=dict(FOOD);mapped=[]
    if level=='abundant':
        p.update(area=55.,water=180.,power=1800.,links=12.,travel=12000.,clothes=15.,care=14.)
        diet.update(ORCHARD=140,DAIRY_PROCESSING=110,FIELD_VEGETABLES=175)
    if reference:
        r=db['regions'][reference];basket=r['fbs'].get('2023',{})
        for key,(code,m) in CATS.items():
            v=basket.get(code,{}).get('kg')
            if v!=None:diet[key]=v*m;mapped.append(key)
        if not mapped:raise ValueError('该参照地没有 2023 食品数量')
        internet=wdi(r,'IT.NET.USER.ZS')
        if internet!=None:p['links']=12*internet/100;mapped.append('links')
    for k,v in overrides.items():
        if k not in p or not isfinite(v) or v<0 or (k=='houseLife' and v<1):raise ValueError('生活参数无效')
        p[k]=v
    return p,diet,mapped

def basket(r,g,p,diet):
    # Non-overlapping end-use proxies. Houses use renewal area, not HOME_COMFORT + its components.
    young,_,old=r['age_shares']
    a=p['area'];cold=g['cdd'];heat=g['hdd'];v=365*p['water']/1000
    lines={**diet,'DELIVERED_POTABLE_WATER':v,'WASTEWATER_PLANT':.8*v,
           'HOUSING_BUILD_CONCRETE':a/p['houseLife'],'HEATING_HEAT_PUMP':heat*p['heat']*a,
           'COOLING_SPLIT_AC':cold*p['cold']*a,'COOK_ELEC':365*p['meal'],'GRID_LOSS_MODERN':p['power'],
           'TELECOM_SERVICE':p['links'],'SCHOOL':young*.8*p['school'],'PRIMARY_CARE':p['visits'],'HOSPITAL':p['bed'],
           'CHILDCARE_DAYCARE':young*20,'ELDERLY_CARE_ASSISTED':old*p['care'],'GARMENT_BASIC_KNIT':p['clothes'],
           'ICE_CAR_COMPACT':p['travel']/(1.8*180000),'REFINERY':p['travel']*.052/1.8}
    return lines
def cost(db,lines,band):
    out={k:0. for k in METRICS}
    for f,qty in lines.items():
        v=db['process'][f]['bands'][band]
        for m in METRICS:
            if v[m]==None:raise ValueError(f'{m} not available for {f}')
            out[m]+=qty*v[m]
        if f=='GRID_LOSS_MODERN':out['power']+=qty
    return out
def life(db,level='modern',reference='',overrides=None,hours=40.,energy=1.,band='mid',reserve=.1,goal='fair',focus='CHN',detail=False,net=None,shock=None,extraWork=0.,skills=False,flex=False,pooled=False):
    if not 0<=reserve<1:raise ValueError('预留比例必须小于 1')
    p,diet,mapped=standard(db,level,reference,overrides or {})
    rows=[];tot=defaultdict(float);gap=defaultdict(float);items=defaultdict(float);country={};plans={}
    for i,r in db['regions'].items():
        pop=r['population']
        if not pop:continue
        workers=employed(r);e=r['energy'].get('2023',{})
        reasons=[]
        if not workers:reasons.append('就业')
        if not r['age_shares']:reasons.append('年龄')
        if e.get('primary_energy_consumption')==None:reasons.append('一次能源')
        if e.get('electricity_demand')==None:reasons.append('电力')
        if any(g['hdd']==None or g['cdd']==None or abs(g['climatePop']-g['pop'])>.01 for g in r['geo']['groups']):reasons.append('气候')
        if net is not None and not any(r['fbs'].get('2023',{}).get(food,{}).get('food') is not None for food,_,_ in GRAINS.values()):reasons.append('粮食')
        if reasons:gap[','.join(reasons)]+=pop
        country[i]=dict(pop=pop,gaps=reasons,workers=workers,groups=[])
        if '年龄' in reasons or '气候' in reasons:continue
        for g in r['geo']['groups']:
            q=basket(r,g,p,diet)
            v=cost(db,q,band)
            v['h']+=extraWork*52
            # The household meter, plus heating, cooling and cooking, cannot be moved offshore.
            onsite=p['power']+sum(q[f]*sum(a[3][band] for a in db['process'][f]['inputs'] if a[0]=='POWER_DELIVERED') for f in ('COOK_ELEC','HEATING_HEAT_PUMP','COOLING_SPLIT_AC'))
            rec=dict(iso=i,bin=g['bin'],pop=g['pop'],onsite=onsite,**v)
            if i==focus or detail:rec['inputs']=q
            country[i]['groups'].append(rec)
            if workers:
                tot['hours']+=v['h']*g['pop'];tot['workers']+=workers*g['pop']/pop;tot['hoursPop']+=g['pop']
            tot['basketPop']+=g['pop']
            for k,x in q.items():items[k]+=x*g['pop']
            for k,x in v.items():tot[k]+=x*g['pop']
            if not reasons:rows.append(rec)
        country[i]['week']=sum(v['h']*v['pop'] for v in country[i]['groups'])/(52*workers) if workers else None
        if reasons:continue
        # Global embodied burdens assigned to demand territory for stress accounting. No phantom cross-border power.
        plans[i]={'h':workers*52*hours,'power':e['electricity_demand']*1e9*energy,'mj':e['primary_energy_consumption']*3.6e9*energy}
    # Elastic upper envelope. Quantities are million equivalent full bundles; no substitutability within bundle.
    P=Problem(); t=P.var(1); weights={}; use=defaultdict(dict)
    for idx,a in enumerate(rows):
        v=P.var(a['pop']/1e6);weights[v]=-1
        P.row('floor',{v:-1,t:a['pop']/1e6},0)
        for k in ['h','mj','power']:use[a['iso'],k][v]=a[k]

    flow={}; routeRows=[]; missingFood=[]; skillsGap=[];linked=set()
    byISO=defaultdict(dict)
    for a,v in zip(rows,weights):byISO[a['iso']][v]=1
    if skills:
        for i in byISO:
            r=db['regions'][i]
            # Seat-years, available bed-days and physician-time screens (proxy, not a staffed roster).
            for name,cap,need in [('school',sum(wdi(r,k) for k in ['SE.PRM.ENRL','SE.SEC.ENRL']) if all(wdi(r,k)!=None for k in ['SE.PRM.ENRL','SE.SEC.ENRL']) else None,r['age_shares'][0]*.8*p['school']),
                ('beds',wdi(r,'SH.MED.BEDS.ZS'),1000*p['bed']/365),
                ('physicians',wdi(r,'SH.MED.PHYS.ZS'),1000*(p['visits']*.25+p['bed']*.5)/(48*max(.01,hours)))]:
                if cap==None:skillsGap.append([i,name]);continue
                if need<=0:continue
                limit=cap/need*(1 if name=='school' else r['population'])
                P.row(i+':'+name,byISO[i],limit/1e6)
                country[i].setdefault('skills',{})[name]=limit/r['population']
    if net is not None:
        nodes,arcs,pairs=net
        supplyRows=defaultdict(dict); routes=defaultdict(dict);receipts=defaultdict(dict)
        sh=shock or {}
        # Keep unmodelled destination flows fixed at baseline. No free diversion from omitted people.
        for (i,j,c),arc in arcs.items():
            if j not in byISO:continue
            hit=(i,j)==(sh.get('fromISO'),sh.get('toISO'))
            v=P.var(arc['cap']*(sh['link'] if hit else 1))
            flow[i,j,c]=v
            supplyRows[i,c][v]=1;receipts[j,c][v]=-1
            if i!=j:routes[i,j][v]=1
        for (i,c),co in supplyRows.items():
            total=sum(arcs[i,j,c]['q'] for j in byISO if (i,j,c) in flow)
            hit=sh.get('source')==i and sh.get('crop','') in ('',c)
            P.row('origin:'+i+':'+c,co,total*(sh.get('supply',1) if hit else 1))
        for (i,j),co in routes.items():
            cap=pairs[i,j]+sh.get('peaks',0)*sum(arcs[i,j,c]['spare'] for c in GRAINS if (i,j,c) in arcs)
            if (i,j)==(sh.get('fromISO'),sh.get('toISO')):cap*=sh.get('link',1)
            P.row('lane:'+i+':'+j,co,cap)
        for i,row in byISO.items():
            group=defaultdict(float);demand=0.;missingCrops=[]
            for c,(_,f,factor) in GRAINS.items():
                coeff=db['process'][f]['bands'][band]
                for k in ('mj','power','h'):
                    for v in row:use[i,k][v]-=diet[f]*coeff[k]
                if (i,c) not in nodes:
                    missingFood.append([i,c]);missingCrops.append(c)
                    if flex:demand+=diet[f]
                    elif diet[f]>0:P.row('grain:'+i+':'+c,{v:diet[f]/factor for v in row},0)
                    continue
                linked.add(i)
                # Allocate unknown-origin food only to its current destination.
                locked=P.var(nodes[i,c]['locked']);receipts[i,c][locked]=-1
                for k in ('mj','power','h'):
                    for v in receipts[i,c]:use[i,k][v]=factor*coeff[k]
                if flex:
                    for v in receipts[i,c]:group[v]=-factor
                    demand+=diet[f]
                else:
                    P.row('grain:'+i+':'+c,{**{v:diet[f]/factor for v in row},**receipts[i,c]},0)
            if missingCrops:country[i]['missingFood']=missingCrops
            if flex and demand>0:P.row('staples:'+i,{**{v:demand for v in row},**group},0)
        for key,v in flow.items():
            i,j,c=key
            km=arcs[key]['km'];road=min(350.,km)*1.25;sea=max(0.,km-350.)*1.3
            use[j,'h'][v]+=(road*.002+sea*.0001)*1.22/1000
            use[j,'mj'][v]+=(road*.65+sea*.12)*1.22/1000
    if pooled:
        # Optimistic relaxation: manufacturing and services can draw on common budgets with no relocation cost.
        for k in ('h','mj','power'):
            coeff=defaultdict(float)
            for i in plans:
                for v,val in use[i,k].items():coeff[v]+=val
            P.row('world:'+k,coeff,sum(v[k] for v in plans.values())*(1-reserve)/1e6)
        for i in plans:
            P.row(i+':meter',{v:g['onsite'] for v,g in zip(byISO[i],country[i]['groups'])},plans[i]['power']*(1-reserve)/1e6)
    else:
        for (i,k),coeff in use.items():
            P.row(i+':'+k,coeff,plans[i][k]*(1-reserve)/1e6)
    sol,cert=P.solve({t:-1})
    floor=max(0.,float(sol.x[t]))
    if goal=='fair':P.row('protect',{t:-1},-max(0,floor-1e-9))
    best,cert2=P.solve(weights)
    routeCert=None;interval=None
    if focus in byISO:
        # Alternative optima before the arbitrary distance tie-break. Preserve the first and second objectives.
        P.row('sameTotal',weights,best.fun+1e-7)
        target=byISO[focus]
        low,c1=P.solve(target)
        high,c2=P.solve({v:-1 for v in target})
        interval=dict(iso=focus,lo=max(0,low.fun*1e6/country[focus]['pop']),hi=min(1,-high.fun*1e6/country[focus]['pop']),cert=[c1,c2])
    if flow:
        # Select a least tonne-km delivery for the chosen resident totals; retain the service optimum.
        if not interval:P.row('served',weights,best.fun+1e-7)
        best,routeCert=P.solve({v:arcs[key]['km']/1000+.001 for key,v in flow.items()})
        routeRows=[[i,j,c,best.x[v]] for (i,j,c),v in flow.items() if best.x[v]>1e-8]
    for a,v in zip(rows,weights):
        a['fraction']=best.x[v]*1e6/a['pop'];tot['coveredPop']+=a['pop'];tot['served']+=best.x[v]*1e6
    for i,limit in plans.items():
        c=country[i];groups=c['groups']
        need={k:sum(a['pop']*a[k] for a in groups) for k in limit}
        c['actualUse']={k:sum(best.x[j]*x for j,x in use[i,k].items())*1e6 for k in limit};c['need']=need;c['limit']={k:v*(1-reserve) for k,v in limit.items()}
        c['meterUse']=sum(a['pop']*a['fraction']*a['onsite'] for a in groups)
        c['bottleneck']=min(limit,key=lambda k:limit[k]/need[k] if need[k]>0 else float("inf"))
        c['bound']=min([1.]+[c['limit'][k]/need[k] for k in limit if need[k]>0])
        c['fraction']=sum(a['pop']*a['fraction'] for a in groups)/c['pop']
    tot['weekly']=tot['hours']/tot['workers']/52
    tot['min']=min(a['fraction'] for a in rows)
    tot['minimumBound']=min(country[i]['bound'] for i in plans)
    if not flex and not pooled:assert floor<=tot['minimumBound']+1e-6
    return dict(interval=interval,pooled=pooled,flex=flex,linkedRegions=len(linked),missingFood=missingFood,skillsGap=skillsGap,allocations=routeRows,routeCert=routeCert,params=p,food=diet,mapped=mapped,totals=dict(tot),missing=dict(gap),country=country,items=dict(items),floor=floor,cert=[cert,cert2],condition=dict(energy=energy,hours=hours,reserve=reserve,goal=goal,band=band))
