# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Allocated requirements, including replacement, are not gross incremental batches."""
import numpy as np
from collections import defaultdict
from scipy.sparse import eye,coo_matrix
from scipy.sparse.linalg import splu
from math import isfinite
from smelter import Smelter
US={'BAKERY':'BAKERY_GOODS','WHEAT_MILL':'FLOUR','ORCHARD':'FRUIT','POULTRY_DRESSING_V41':'POULTRY','GRID_LOSS_MODERN':'POWER','RICE_MILL':'RICE','CANE_SUGAR_MILL':'SUGAR'}
METRICS=['h','mj','power','carbon','capital']
class Chain:
    def __init__(self,db,band='mid'):
        self.db=db;self.band=band; self.fs=db['process']
        self.keys=list(self.fs)
        self.id={f:i for i,f in enumerate(self.keys)}
        self.od=defaultdict(list)
        for r in db['od']:self.od[r['consumer_factory_id'],r['supplier_factory_id']].append(r)
        inputs=[]; self.raw=defaultdict(list); self.parts=defaultdict(list)
        for f,r in self.fs.items():
            b=r['bands'][band]
            for item,unit,key,by in r['inputs']:
                z=by.get(band)
                if z==None or not b['ref'] or b['share']==None:raise ValueError((f,item,band))
                a=z*b['share']/b['ref']
                if a<0:raise ValueError((f,item,a))
                if key not in self.id:
                    self.raw[f].append((item,unit,a));continue
                inputs.append((self.id[key],self.id[f],a))
                self.parts[f].append((key,item,unit,a))
        self.smelter=Smelter(db,band,self.raw,self.parts)
        rr,cc,aa=zip(*inputs);n=len(self.keys)
        self.A=coo_matrix((aa,(rr,cc)),shape=(n,n)).tocsc()
        self.system=eye(n,format='csc')-self.A
        self.factor=splu(self.system)
    def trace(self,key,qty=1.,blocked=''):
        if key not in self.id or qty<=0 or not isfinite(qty):raise ValueError('请选择有效工艺和正数量')
        if blocked and blocked not in self.db['pins']:raise ValueError('未知厂址')
        f=self.fs[key];b=f['bands'][self.band];y=np.zeros(len(self.id));y[self.id[key]]=qty
        x=self.factor.solve(y)
        for _ in range(2):x+=self.factor.solve(y-self.system@x)
        # Independently use nonnegative successive substitution to avoid roundoff in disconnected industries.
        z=y.copy()
        for it in range(500):
            step=y+self.A@z
            if np.max(abs(step-z)/np.maximum(qty,abs(step)))<1e-13:break
            z=step
        else:raise ArithmeticError('循环投入未收敛')
        diff=np.max(abs(x-step))
        relative=np.max(abs(x-step)/np.maximum(qty,abs(step)))
        if relative>1e-8 or np.min(step)<0:raise ArithmeticError('分解求解与非负迭代不符')
        x=step
        totals={m:qty*b[m] if b[m]!=None else None for m in METRICS}
        raw=defaultdict(float);activities=[]; routes=[]; missing=defaultdict(float)
        # Factory pair witnesses are kept distinct. A missing route cannot be a zero-cost route.
        reachable={key}; stack=[key]
        while stack:
            for k,_,_,a in self.parts[stack.pop()]:
                if a>0 and k not in reachable:reachable.add(k);stack.append(k)
        for j in np.flatnonzero(x>0):
            if self.keys[j] not in reachable:continue
            k=self.keys[j]; r=self.fs[k]; v=x[j]
            activities.append([k,v,r['unit']])
            for item,unit,a in self.raw[k]:raw[item,unit]+=a*v
            for u,item,unit,a in self.parts[k]:
                if unit!='kg':continue
                pair=(r['factory'],self.fs[u]['factory'])
                choices=[p for p in self.od.get(pair,[]) if blocked not in {p['consumer_pin_id'],p['winning_origin_pin_id']}]
                if not choices:missing[pair]+=a*v;continue
                p=min(choices,key=lambda p:float(p['total_energy_MJ_t']))
                routes.append(dict(product=item,kg=a*v,src=p['origin_facility'],dst=p['consumer_facility'],a=p['winning_origin_pin_id'],b=p['consumer_pin_id'],mode=p['dominant_mode'],km=float(p['total_km_est']),mj=a*v*float(p['total_energy_MJ_t'])/1000,h=a*v*float(p['total_labor_h_t'])/1000,options=len(choices)))
        up={m:sum(a*qty*self.fs[k]['bands'][self.band][m] for k,_,_,a in self.parts[key] if self.fs[k]['bands'][self.band][m]!=None) for m in ['mj','h']}
        residual={m:totals[m]-up[m] for m in up}
        price=self.db['us'].get(US.get(key))
        wage=self.db['regions']['USA']['lab'].get('wage')
        burden=price['price']*qty/wage['value'] if price and wage and wage['year']==2023 else None
        return dict(key=key,item=f['item'],unit=f['unit'],qty=qty,band=self.band,totals=totals,allocatedShare=b['share'],
                    upstream=up,unallocatedResidual=residual,price=price,wage=wage,buyH=burden,blocked=blocked,
                    smelterGas=self.smelter.trace(key,qty,activities),
                    batch=self.db['products'].get(f['factory'],[]),cuts=f['cuts'],top=f['upstream'],
                    balance=max(abs(self.system@x-y)),iterationDiff=diff,scaledDiff=relative,iterations=it+1,
                    activities=sorted(activities,key=lambda t:-t[1]),raw=sorted([[i,u,v] for (i,u),v in raw.items()],key=lambda t:-t[2]),
                    parts=[[k,i,u,a*qty] for k,i,u,a in self.parts[key]],routes=sorted(routes,key=lambda t:-t['mj']),
                    missingPairs=sorted([[a,b,v] for (a,b),v in missing.items()],key=lambda t:-t[2]),
                    freightWitnessMJ=sum(a['mj'] for a in routes),freightWitnessH=sum(a['h'] for a in routes))
