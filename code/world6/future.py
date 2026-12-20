# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Finite-horizon investment experiment on underserved access, same 2023 origin for each path."""
from living import wdi,employed,cost
from dispatch import Problem
from collections import defaultdict
from math import isfinite
PATHS=['base','trend','city','poly','stay','mix']
def design(db,km,mode,people,*,band,kwh,road,scale,crowd,solar,moveArea,maintenance):
    # One off gross additions per newly served resident. Radius is a proxy, NOT a road.
    move={'city':1.,'poly':.22,'stay':0.}[mode]
    last={'city':3.,'poly':max(4,km*.26),'stay':km}[mode]
    users={'city':25000,'poly':5000,'stay':600}[mode]*scale
    # Fraction of branch required as net new road; longitudinal distribution lines are separate.
    kmRoad=last*road/users
    urbanLoad=(1+crowd*move)
    local={'city':.04,'poly':.16,'stay':.23}[mode]
    gen=kwh/(1-local)
    pv=gen/(solar*1000)
    public={'city':2.,'poly':2.3,'stay':.35}[mode]
    plant={'city':.15,'poly':1.8,'stay':.1}[mode]
    lines={'PV_BUILD_V43':pv,'GRID_BUILD_V42':last/users,'ROAD_BUILD':kmRoad*5000,
           'HOUSING_BUILD_CONCRETE':move*moveArea*urbanLoad,'PUBLIC_BUILD':public*urbanLoad,'GENERAL_PLANT_BUILD':plant}
    b=cost(db,lines,band)
    training={'city':10.,'poly':80.,'stay':22.}[mode]
    b['h']+=move*(30+km/35)+training
    b['mj']+=move*(500+km*.8)+training*4
    b['training']=training
    b['pv']=pv;b['sites']=1/users;b['road']=kmRoad
    # Maintenance and field service; no second amortization of the original plant.
    s=db['process']['SOLAR_POWER']['bands'][band]
    op=cost(db,{'ROAD_RENEW_V42':kmRoad*5000/12},band)
    op['h']+=gen*s['opH']+maintenance*(b['h']-training)*.008+last*.03+{'city':2,'poly':3.5,'stay':4.5}[mode]
    op['mj']+=maintenance*b['mj']*.009+last*.85
    op['sunMJ']=gen*3.6
    op['power']+=gen*.008
    return dict(build=b,op=op,move=move,lines=lines,lead={'city':3,'poly':4,'stay':2}[mode],last=last,loss=local)

def future(db,iso='IND',years=15,migration=.5,budget=.01,kwh=600.,road=.1,scale=1.,crowd=.25,solar=1450.,moveArea=25.,maintenance=1.,band='mid',incidence='uniform',hours=40.,weight=0.5,energy=1.):
    r=db['regions'][iso];pop=r['population'];lab=employed(r);e=r['energy'].get('2023',{})
    access=wdi(r,'EG.ELC.ACCS.ZS')
    if not pop or access==None or not lab or not e.get('electricity_demand') or not e.get('primary_energy_consumption'):
        raise ValueError('缺通电率、就业或能源基准，保留未知，无法算此路径')
    if not 5<=years<=25 or not 0<=migration<=1 or not 0<=budget<=.3 or solar<=0 or scale<=0:raise ValueError('路径参数超出范围')
    total=pop*(100-access)/100
    groups=[];unlocated=0.;remaining=total
    for g in sorted(r['geo']['groups'],key=lambda a:-a['bin']):
        q=total*g['pop']/pop if incidence=='uniform' else min(g['pop'],remaining)
        remaining=max(0,remaining-q)
        if g['km']==None:unlocated+=q;continue
        if q>1e-6:
            choices={mode:design(db,g['km'],mode,q,band=band,kwh=kwh,road=road,scale=scale,crowd=crowd,solar=solar,moveArea=moveArea,maintenance=maintenance) for mode in ['city','poly','stay']}
            groups.append(dict(bin=g['bin'],km=g['km'],q=q,choices=choices))
    supply=dict(h=lab*hours*52*budget,mj=e['primary_energy_consumption']*3.6e9*budget*energy,power=e['electricity_demand']*1e9*budget*energy)
    # All construction, instruction, operations & replacement share the annual envelopes.
    limits={**supply,'training':supply['h']*.12,'pv':supply['power']/250000.,'road':supply['mj']/5e6}
    prior=wdi(r,'EG.ELC.ACCS.ZS','2018')
    pace=None if prior is None else max(0,access-prior)*pop/500
    paths={}
    for path in PATHS:
        if path=='trend' and pace is None:continue
        P=Problem();starts={};land=defaultdict(dict);mobility={};constraints=defaultdict(dict);obj={};benefit={}
        for g in groups:
            for mode,a in g['choices'].items():
                if path not in ('mix','trend',mode):continue
                L=a['lead']
                for y in range(1,years-L+1):
                    j=P.var(1.)
                    q=g['q'];starts[j]=(g,mode,a,y)
                    land[g['bin']][j]=1
                    if a['move']:mobility[j]=a['move']*q
                    score=0
                    for z in range(y,years+1):
                        for k,lim in limits.items():
                            # Construction spread through the lead. Nothing delivered until completion.
                            u=(a['build'][k]/L if z<y+L else a['op'].get(k,0))*q
                            if u:constraints[z,k][j]=u/max(lim,1)
                            if k=='h':score+=weight*u/max(supply['h'],1)
                            if k=='mj':score+=(1-weight)*u/max(supply['mj'],1)
                    obj[j]=score;benefit[j]=-q*(years-y-L+1)/max(1,total)
        series=[];certs=[];projects=[]
        if starts:
            if path=='trend':
                # Cumulative target ceiling from the previous five years. Same budgets, leads and service conditions.
                for t in range(1,years+1):
                    P.row('pace'+str(t),{j:g['q']/max(1,total) for j,(g,m,a,y) in starts.items() if y+a['lead']<=t},t*pace/max(1,total))
            for k,v in land.items():P.row('bin'+str(k),v,1.)
            P.row('voluntary',{j:q/max(1,total) for j,q in mobility.items()},migration)
            for (yr,k),coeff in constraints.items():P.row(str(yr)+k,coeff,min(1,limits[k]))
            best,c=P.solve(benefit);certs.append(c)
            P.row('years',benefit,best.fun+1e-8)
            s,c=P.solve(obj);certs.append(c)
            for j,(g,m,a,y) in starts.items():
                q=s.x[j]*g['q']
                if q>1e-7:projects.append(dict(bin=g['bin'],mode=m,people=q,start=y,online=y+a['lead']))
        for y in range(years+1):
            builds=defaultdict(float);ops=defaultdict(float);new=working=moved=0.;modes=defaultdict(float)
            for j,(g,m,a,z) in starts.items():
                q=s.x[j]*g['q']
                if y<z:continue
                if y<z+a['lead']:
                    working+=q
                    for k,v in a['build'].items():builds[k]+=v*q/a['lead']
                else:
                    new+=q;moved+=q*a['move'];modes[m]+=q
                    for k,v in a['op'].items():ops[k]+=v*q
            assert new<=total+1e-3 and moved<=total*migration+1e-3
            for k,v in limits.items():assert builds[k]+ops[k]<=v*1.000005+.01,(k,v,builds[k]+ops[k])
            series.append(dict(year=2023+y,connected=new,construction=working,moved=moved,missing=total-new,
                        deliveredKwh=new*kwh,idleHousingAreaProxy=moved*moveArea,build=dict(builds),op=dict(ops),modes=dict(modes)))
        paths[path]=dict(series=series,projects=projects,cert=certs,yearsServed=sum(v['connected'] for v in series),
            hours=sum(v['build']['h']+v['op']['h'] for v in series),mj=sum(v['build']['mj']+v['op']['mj'] for v in series))
    return dict(iso=iso,pace=pace,access=access,pop=pop,target=total,missingDistance=unlocated,limits=limits,groups=groups,paths=paths)
