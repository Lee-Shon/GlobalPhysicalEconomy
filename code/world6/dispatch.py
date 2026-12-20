# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Annual multi-commodity food corridors. Physical units are kt, million h, TJ.
The feasible set is conditional on a documented matching rule. It is NOT a world frontier.
"""
from collections import defaultdict
from math import radians,sin,cos,asin,sqrt
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import numpy as np
GRAINS={'15':('2511','WHEAT_MILL',.76),'56':('2514','FIELD_GRAINS_RAINFED',1.),'31':('2807','RICE_MILL',.67)}
def distance(a,b):
    x,y=map(radians,a);u,v=map(radians,b)
    return 12742*asin(min(1,sqrt(sin((v-y)/2)**2+cos(y)*cos(v)*sin((u-x)/2)**2)))
def network(db,year='2023',quarantine=True):
    regions=db['regions']; nodes={}; missing_sources=[]
    for loc,r in regions.items():
        if not r['population']:continue
        fbs_yr=r['fbs'].get(year,{})
        has_any_fbs=bool(fbs_yr)
        for c,(food,_,factor) in GRAINS.items():
            q=fbs_yr.get(food,{})
            if not q or q.get('food') is None:
                if has_any_fbs:
                    missing_sources.append((loc,c,r['population']))
                continue
            if q.get('food',0)<=0:continue
            terms=('prod','imports','exports','stock','supply')
            discrepancy=None if not all(k in q for k in terms) else q['prod']+q['imports']-q['exports']-q['stock']-q['supply']
            # Five terms rounded to whole kt allow 2.5 kt. Keep the reported diet, withhold disputed production from routing.
            limit=q.get('prod')
            if quarantine and discrepancy!=None and abs(discrepancy)>2.5:limit=max(0,limit-abs(discrepancy))
            nodes[loc,c]=dict(food=q['food'],prod=limit,unreconciled=discrepancy,imports=q.get('imports'),exports=q.get('exports'),stock=q.get('stock'),kg=q.get('kg'),kcal=q.get('kcal'),protein=q.get('protein'))
    # Split all-use imports proportionally across uses. Re-exports are never treated as production.
    raw=defaultdict(dict);tot=defaultdict(float)
    for i,j,c,y,q,flag in db['links']:
        if (i,c) not in nodes or (j,c) not in nodes or y>year:continue
        assert y not in raw[i,j,c]
        raw[i,j,c][y]=(q,flag)
        if y==year:tot[j,c]+=q
    provisional={};out=defaultdict(float)
    for (i,j,c),history in raw.items():
        if year not in history:continue
        a,b=nodes[i,c],nodes[j,c]
        if any(x is None or x<=0 for x in [a['prod'],a['exports'],b['imports']]) or b['prod'] is None:continue
        imp=b['imports']; avail=max(imp,imp+b['prod'])
        exposure=min(imp,b['food']*imp/avail)
        q=history[year][0]
        share=min(q/tot[j,c],q/GRAINS[c][2]/imp if c=='31' else q/imp)
        provisional[i,j,c]=exposure*share
        out[i,c]+=provisional[i,j,c]
    links={};pairs=defaultdict(float);sold=defaultdict(float);received=defaultdict(float)
    for (i,j,c),q0 in provisional.items():
        a=nodes[i,c]; q=q0*min(1,a['prod']/out[i,c],a['exports']/out[i,c])
        if q<=1e-6:continue
        h=raw[i,j,c];v,flag=h[year]
        coords=[regions[k]['geo']['center'] for k in [i,j]]
        km=distance(*coords)
        # Single observed-year outer bound, then a sensitivity with observed earlier peaks.
        cap=max(x[0] for x in h.values())/(GRAINS[c][2] if c=='31' else 1)
        links[i,j,c]=dict(q=q,km=km,cap=max(q,cap),spare=cap-v/(GRAINS[c][2] if c=='31' else 1),observed=v,flag=flag)
        pairs[i,j]+=q
        sold[i,c]+=q;received[j,c]+=q
    for (j,c),n in nodes.items():
        local=0 if n['prod'] is None else max(0,min(n['prod']-sold[j,c],n['food']-received[j,c]))
        if local>1e-7:links[j,j,c]=dict(q=local,km=0,cap=local+sold[j,c],observed=None,flag='model')
        n.update(origin=local+sold[j,c],locked=max(0,n['food']-local-received[j,c]),local=local)
    nodes['_meta_missing_sources']=missing_sources
    return nodes,links,dict(pairs)

class Problem:
    def __init__(self):
        self.bounds=[];self.rows=[];self.rhs=[];self.names=[]
    def var(self,limit=None):
        self.bounds.append((0,limit));return len(self.bounds)-1
    def row(self,key,coeff,rhs):
        self.names.append(key);self.rows.append(coeff);self.rhs.append(rhs)
    def solve(self,cost):
        xyz=[(i,j,v) for i,row in enumerate(self.rows) for j,v in row.items() if v]
        i,j,v=zip(*xyz)
        A=coo_matrix((v,(i,j)),shape=(len(self.rows),len(self.bounds))).tocsr()
        b=np.array(self.rhs)
        obj=np.zeros(len(self.bounds))
        for j,v in cost.items():obj[j]=v
        r=linprog(obj,A_ub=A,b_ub=b,bounds=self.bounds,method='highs',options={'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
        if not r.success:raise ArithmeticError(f'HiGHS {r.status}: {r.message}')
        upper=np.array([hi if hi!=None else 0 for _,hi in self.bounds])
        dual=float(np.sum(b*r.ineqlin.marginals)+np.sum(upper*r.upper.marginals)+np.sum(np.array([lo for lo,hi in self.bounds])*r.lower.marginals))
        station=obj-A.T@r.ineqlin.marginals-r.lower.marginals-r.upper.marginals
        cert=dict(primal=r.fun,dual=dual,gap=abs(r.fun-dual),maxViolation=max(0.,max(A@r.x-b)),stationarity=max(abs(station)),variables=len(obj),constraints=len(b))
        return r,cert

def solve(db,net,*,target=1.,goal='energy',source='',crop='',supply=1.,fromISO='',toISO='',link=1.,budgetH=1.,budgetE=1.,match=True,backhaul=False,info=1.,band='mid',congestion=.35,freight=1.,reference='',detail=True,peaks=0.):
    if goal not in ('energy','hours','joint','fair','total'):raise ValueError('目标无效')
    nodes_raw,arcs,pairs=net
    missing_sources=nodes_raw.get('_meta_missing_sources',[])
    nodes={k:v for k,v in nodes_raw.items() if k!='_meta_missing_sources'}
    reg=db['regions']
    if crop and crop not in GRAINS:raise ValueError('谷物代码无效')
    if source and not any(i==source and (not crop or c==crop) and n['origin']>0 for (i,c),n in nodes.items()):raise ValueError('该品类无可调产地记录')
    if (fromISO or toISO) and (fromISO,toISO) not in pairs:raise ValueError('该方向未匹配到食品贸易，不能假设通道存在')
    if reference and any((reference,c) not in nodes for c in GRAINS):raise ValueError('参照地缺少一种或多种食用谷物记录')
    P=Problem()
    H={};E={};T={};use=defaultdict(dict);arr=defaultdict(dict);via=defaultdict(dict);X={};base={};targets={}
    extraH=0.;extraE=0.
    bH=0.;bE=0.
    for (i,j,c),a in arcs.items():
        b=db['process'][GRAINS[c][1]]['bands'][band]
        factor=GRAINS[c][2]
        limit=a['cap'] if match else a['q']
        if i!=j and (i,j)==(fromISO,toISO):limit*=link
        v=P.var(limit);X[i,j,c]=v;base[v]=a['q']
        use[i,c][v]=1;arr[j,c][v]=1
        # proxy door-to-door energy and crew time, ocean share is a sensitivity, not a mapped road.
        road=min(350.,a['km'])*1.25; sea=max(0.,a['km']-350.)*1.3
        en=freight*(road*.65+sea*.12)/1000
        hr=freight*(road*.002+sea*.0001)/1000
        if i!=j:via[i,j][v]=1
        H[v]=b['h']*factor+hr*1.22
        E[v]=b['mj']*factor+en*1.22
        T[v]=(hr,en)
        bH+=a['q']*(b['h']*factor+hr*1.22);bE+=a['q']*(b['mj']*factor+en*1.22)
    for ij,coeff in via.items():
        q=pairs[ij];cap=(q+peaks*sum(arcs[(ij[0],ij[1],c)]['spare'] for c in GRAINS if (ij[0],ij[1],c) in arcs))*(link if ij==(fromISO,toISO) else 1.)
        P.row('route:'+':'.join(ij),coeff,cap)
        v=P.var(cap*.25)
        P.row('busy:'+':'.join(ij),{**coeff,v:-1},cap*.75)
        h,e=T[next(iter(coeff))]
        H[v]=congestion*h;E[v]=congestion*e;base[v]=q*.25
        bH+=H[v]*base[v];bE+=E[v]*base[v]
        # Additional dispatch operations for each managed corridor, h and MJ/year.
        extraH+=info*(int(match)*6+int(backhaul)*18)/1e6
        extraE+=info*(int(match)*36+int(backhaul)*90)/1e6
    paired={}
    if backhaul:
        for (i,j),row in via.items():
            if i>=j or (j,i) not in via:continue
            v=P.var(min(pairs[i,j],pairs[j,i]))
            for k in [(i,j),(j,i)]:
                P.row('return:'+':'.join(k),{v:1,**{w:-1 for w in via[k]}},0)
            # Annual reverse tonnes are an upper bound. No matching across absent directions.
            h0,e0=T[next(iter(row))]; H[v]=-2*.22*h0;E[v]=-2*.22*e0;paired[i,j]=v
    for (i,c),row in use.items():
        P.row('source:'+i+':'+c,row,nodes[i,c]['origin']*(supply if i==source and (not crop or c==crop) else 1.))
    if extraH>bH*budgetH or extraE>bE*budgetE:raise ValueError('调度管理自身开销超过资源预算')
    P.row('hours',H,bH*budgetH-extraH)
    P.row('energy',E,bE*budgetE-extraE)
    t=P.var(1)
    service={};weights={};denom=sum(n['food'] for n in nodes.values())
    for (i,c),n in nodes.items():
        d=n['food']*target
        if reference:
            d=nodes[reference,c]['food']/reg[reference]['population']*reg[i]['population']*target
        targets[i,c]=d
        v=P.var(d);service[i,c]=v
        P.row('food:'+i+':'+c,{v:1,**{j:-1 for j in arr[i,c]}},n['locked'])
        P.row('floor:'+i+':'+c,{t:d,v:-1},0)
        weights[v]=-1
    certs={};floor=None
    if goal=='fair':
        r,certs['minShare']=P.solve({t:-1})
        floor=r.x[t];P.row('floorMin',{t:-1},-max(0,floor-1e-8))
    r,certs['supply']=P.solve(weights)
    # Segregate shortage from cost. Maximizing tonnes never silently restores an infeasible floor.
    if abs(r.fun+sum(targets.values()))<1e-6:
        for v in service.values():P.bounds[v]=(P.bounds[v][1],)*2
    else:P.row('served',weights,r.fun+1e-6)
    wh=1 if goal=='hours' else (0 if goal=='energy' else .5)
    cost={v:wh*H[v]*denom/bH+(1-wh)*E[v]*denom/bE for v in H}
    r,certs['cost']=P.solve(cost)
    x=r.x
    h=sum(x[v]*a for v,a in H.items())+extraH
    e=sum(x[v]*a for v,a in E.items())+extraE
    result=[];flows=[];affected=defaultdict(float);changed=0.
    for (i,c),v in service.items():
        n=nodes[i,c];d=targets[i,c];got=n['locked']+sum(x[w] for w in arr[i,c])
        deficit=max(0.,d-got)
        if deficit>1e-4:affected[i]=max(affected[i],deficit/d)
        result.append(dict(iso=i,crop=c,base=n['food'],target=d,served=got,short=deficit,locked=n['locked'],output=sum(x[k] for k in use[i,c]),origin=n['origin'],ratio=min(1.,got/d) if d else 1.,kcalChange=(got/n['food']-1)*n['kcal'] if n['kcal']!=None else None))
    for (i,j,c),v in X.items():
        a=arcs[i,j,c]
        changed+=abs(a['q']-x[v])
        if detail:flows.append(dict(origin=i,dest=j,crop=c,kt=x[v],delta=x[v]-a['q'],**a))
    active=sorted(([k,m,s] for k,m,s in zip(P.names,r.ineqlin.marginals,r.ineqlin.residual) if abs(m)>1e-8 and not k.startswith(('food:','floor:','busy:'))),key=lambda a:a[1])
    shortage=sum(a['short'] for a in result)
    missing_pop=sum(p for _,_,p in missing_sources)
    return dict(balanceAlerts=[[i,c,n['unreconciled']] for (i,c),n in nodes.items() if abs(n['unreconciled'] or 0)>2.5],
        missingSources=[[i,c] for i,c,_ in missing_sources],missingSourcePop=missing_pop,
        missingSourceWarning=('存在主粮缺源记录，minShare 仅覆盖有源国家，不可将缺源视为达标' if missing_sources else ''),
        incompleteBalance=sum(1 for n in nodes.values() if n['unreconciled']==None),reversedFlows=[[i,j,x[v]] for (i,j),v in paired.items() if x[v]>1e-10] if detail else [],pairedKt=sum(x[v] for v in paired.values()),hoursMh=h,energyTJ=e,baseHoursMh=bH,baseEnergyTJ=bE,extraHoursMh=extraH,extraTJ=extraE,changedKt=changed,
        trackedKt=denom,lockedKt=sum(n['locked'] for n in nodes.values()),shortKt=shortage,comparable=bool(shortage<1e-4 and not reference and target==1 and not missing_sources),
        minShare=min(a['ratio'] for a in result),fairOpt=floor,regionsShort=len(affected),populationInShortRegions=sum(reg[k]['population'] for k in affected),
        rows=result if detail else [],flows=sorted(flows,key=lambda a:-abs(a['delta'])),certificate=certs,duals=active[:35],objective=goal)
