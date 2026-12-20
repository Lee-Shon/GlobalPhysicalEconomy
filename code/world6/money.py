# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Hold-out test. No route price predictions are used as observed data."""
from evidence import read,DATA,OLD
from living import wdi
from statistics import mean
import numpy as np
def cell(a,**kw):
    j=0
    for k,n in zip(a['id'],a['size']):
        idx=a['dimension'][k]['category']['index']
        ix=idx.get(kw.get(k)) if k in kw else (0 if n==1 else None)
        if ix==None:return None
        j=j*n+ix
    return a['value'].get(str(j))

def valuation(db,bill=3500,band='mid',inputs=None):
    if not 2500<=bill<5000:raise ValueError('当前含税价仅对应 2500–4999 kWh 年用电档')
    p=OLD/'全球国别成本与市场价底座-v1/raw_sources'
    a=inputs['tariffs'] if inputs else read(p/'commodities_energy/raw_downloads/nrg_pc_204.json')
    maps=inputs['mapping'].copy() if inputs else {r['id']:r['iso2Code'] for r in read(p/'macro_labor/raw_downloads/wb_countries.json')[1]}
    maps.update(GRC='EL',XKX='XK')
    inc=[read(DATA/i) for i in ('income.json','income2024.json')]
    result=[]
    for iso,r in db['regions'].items():
        if not r['tariff']:continue
        geo=maps[iso]
        def price(tax):
            vals=[cell(a,nrg_cons='KWH2500-4999',geo=geo,tax=tax,time='2023-S'+s) for s in ['1','2']]
            return mean(vals) if None not in vals else None
        gross,net=price('I_TAX'),price('X_TAX')
        if gross==None:continue
        y0,y=[cell(x,geo=geo,age='TOTAL',sex='T',statinfo='MED_EI') for x in inc]
        wage=r['lab'].get('wage')
        burden=bill*mean(r['tariff'][t] for t in ('2023-S1','2023-S2'))/wage['value'] if wage and wage['year']==2023 and wage['value']>0 else None
        e=r['energy'].get('2023',{})
        cols={k.upper()+'_POWER':e.get(k+'_electricity') for k in ['solar','wind','coal','gas','oil','nuclear','hydro']}
        cols['BIOMASS_POWER']=e.get('biofuel_electricity')
        loss=wdi(r,'EG.ELC.LOSS.ZS')
        mix={};frac=None
        if e.get('electricity_generation') and loss!=None and 0<=loss<100:
            seen=sum(v for v in cols.values() if v!=None)
            frac=seen/e['electricity_generation']
            if .95<=frac<=1.01:
                for m in ['h','mj']:
                    mix[m]=bill*sum(v*db['process'][f]['bands'][band][m] for f,v in cols.items() if v!=None)/seen/(1-loss/100)
        result.append(dict(iso=iso,price=gross,untaxed=net,tax=(gross-net)*bill if net!=None else None,EUR=gross*bill,median=y,prevMedian=y0,
            share=gross*bill/y if y else None,buyH=burden,loss=loss,covered=frac,**mix))
    rows=[r for r in result if r.get('mj')!=None and r['median']]
    tests={}
    for name,fields in [('constant',[]),('labor',['h']),('energy',['mj']),('income',['median']),('combined',['mj','h','median'])]:
        errs=[]
        for r in rows:
            train=[s for s in rows if s!=r]
            design=lambda s:[1.]+[np.log(s[k]) for k in fields]
            coef=np.linalg.lstsq([design(s) for s in train],[np.log(s['price']) for s in train],rcond=None)[0]
            pred=float(np.exp(np.sum(coef*design(r))))
            errs.append([r['iso'],r['price'],pred,abs(pred-r['price'])])
        tests[name]=dict(n=len(errs),mae=mean(z[-1] for z in errs),worst=max(errs,key=lambda z:z[-1]))
    return dict(rows=result,tests=tests,bill=bill)

def household(db,units,p,*,bill=3500,band='mid',**settings):
    """Counterfactual household at an equal monthly profile. National pricing proxy, no geographic tariff claim."""
    from plants import redispatch
    us=db['regions']['USA']
    lost=wdi(us,'EG.ELC.LOSS.ZS')/100
    offer={**p,**settings}
    added=bill/(1-lost)/1000
    original=redispatch(units,**offer)
    second=redispatch(units,additional=added,**offer)
    reference=db['us']['POWER'];salary=us['lab']['wage']
    rows=[]
    for x,y in zip(original['months'],second['months']):
        physical=max(0.,min(added/12,y['served']-x['served']))
        displaced=max(0.,min(added/12,y['served'])-physical)
        rows.append(dict(month=x['month'],possibleKwh=1000*(1-lost)*physical,displacedKwh=1000*(1-lost)*displaced,
                         extraGas=y['modelFuel']-x['modelFuel'],incrementMWh=physical))
    tariff=reference['price']*bill
    return dict(bill=bill,loss=lost,market=reference,earnings=salary,priceUSD=tariff,buyH=tariff/salary['value'],
        addedMwh=added,monthly=rows,newService=sum(v['possibleKwh'] for v in rows),displaced=sum(v['displacedKwh'] for v in rows),
        gas=sum(v['extraGas'] for v in rows),physical={k:v*bill for k,v in db['process']['GRID_LOSS_MODERN']['bands'][band].items() if k in ('h','mj','capital','carbon')},
        base=original['totals'],trial=second['totals'])
