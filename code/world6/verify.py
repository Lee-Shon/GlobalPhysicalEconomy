# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Independent arithmetic checks from the saved records. Only the Python standard library is used."""
from collections import defaultdict
from math import isclose,log,exp
from statistics import mean,median
from pathlib import Path
import csv,gzip,json,hashlib,sys
if not __debug__:raise RuntimeError('请勿关闭断言')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
D=ROOT/'v6'
I=D/'inputs'
def get(p):
    if isinstance(p,str):p=D/(p+'.json.gz')
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as file:return json.load(file)
def sha(p):
    with p.open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
def eq(a,b,tol=1e-6):
    assert isclose(a,b,abs_tol=tol,rel_tol=1e-8),(a,b)
def limit(a,b,tol=1e-6):
    if a>b:eq(a,b,tol)
def certify(c):
    if not c:return
    limit(abs(c['primal']-c['dual'])/(1+abs(c['primal'])),1e-6)
    limit(c['stationarity'],2e-5)
    limit(c['maxViolation'],1e-6)
R=get(D/'results.json')
S=get(D/'sources.json')
db=get(I/'world.json.gz')
regions=db['regions']
foods={'15':('2511','WHEAT_MILL',.76),'31':('2807','RICE_MILL',.67),'56':('2514','FIELD_GRAINS_RAINFED',1.)}
def inputs():
    assert S['worldSHA256']==sha(I/'world.json.gz')
    for group,root in [('hashes',D),('model',HERE)]:
        for k,v in R[group].items():assert sha(root/k)==v,k
    for k,v in S['files'].items():assert sha(ROOT/k)==v,k
    raw={k+('.csv' if k=='energy' else '.zip'):S[k]['sha256'] for k in ('energy','trade','wdi','fbs')}
    raw.update(S['EIA'])
    for k,v in raw.items():
        if (I/k).is_file() or '--originals' in sys.argv:assert sha(I/k)==v,k
    print('本地来源',len(S['files']),'计算文件',len(R['model']),'情景包',len(R['hashes']),'在机原档',sum((I/k).is_file() for k in raw))
def population():
    w=get(I/'wdi.json.gz')['values']
    fbs=get(I/'fbs.json.gz')['values']
    spatial=get(I/'spatial.json')['geo']
    truth=get('reality')
    assert len(regions)==250
    cells=0;pop=0;missing=0;alerts=[]
    for i,r in regions.items():
        if not r['population']:continue
        g=spatial[i]['groups']
        eq(sum(x['pop'] for x in g),r['population'],.01)
        cells+=sum(x['cells'] for x in g);pop+=r['population']
        basket=fbs.get(r['statCode'],{}).get('2023',{})
        for code,_,_ in foods.values():
            b=basket.get(code,{})
            if b.get('food',0)<=0:continue
            try:q=b['prod']+b['imports']-b['exports']-b['stock']-b['supply']
            except KeyError:missing+=1;continue
            if abs(q)>2.5:alerts.append((i,code,q))
    eq(pop,R['world']['population']);eq(cells,R['world']['cells'])
    for key,source,field in [('safe','SH.H2O.SMDW.ZS','world'),('basic','SH.H2O.BASW.ZS','basic')]:
        lo=hi=0
        for i,r in truth[key]['regions'].items():
            rates=[w.get(i,{}).get(j,{}).get('2023') for j in ['EG.ELC.ACCS.ZS','EG.CFT.ACCS.ZS',source]]
            lower=max(0,1-sum(1 if x is None else 1-min(1,max(0,x/100)) for x in rates))
            upper=min(1 if x is None else min(1,max(0,x/100)) for x in rates)
            eq(r['joint']['lower'],lower);eq(r['joint']['upper'],upper)
            lo+=lower*regions[i]['population'];hi+=upper*regions[i]['population']
        eq(lo,R[field]['jointMin']);eq(hi,R[field]['jointMax'])
    print('人口',round(pop),'格',cells,'供需缺项',missing,'超出舍入差',alerts)
    assert missing==125 and alerts==[('VNM','2511',92.)]
def transport(km):
    a=min(350,km)*1.25;b=max(km-350,0)*1.3
    return (2*a+.1*b)/1e6,(650*a+120*b)/1e6
def grain():
    cases=get('dispatch')
    ref=cases['asMatched']['result']
    edges={(x['origin'],x['dest'],x['crop']):x for x in ref['flows']}
    stock={(x['iso'],x['crop']):x for x in ref['rows']}
    cap=defaultdict(float);spare=defaultdict(float);over={}
    for (i,j,c),a in edges.items():
        if i==j:continue
        cap[i,j]+=a['q'];spare[i,j]+=a['spare'];over[i,j]=transport(a['km'])
    assert len(edges)==4793 and len(stock)==514
    def account(flow,opts,back,info):
        routes=defaultdict(float);output=defaultdict(float);receipt=defaultdict(float)
        h=e=0
        for i,j,c,q in flow:
            a=edges[i,j,c];limit(0,q)
            limit(q,a['cap'] if opts.get('match',True) else a['q'])
            code,k,factor=foods[c];b=db['process'][k]['bands']['mid']
            h+=q*factor*b['h'];e+=q*factor*b['mj']
            output[i,c]+=q;receipt[j,c]+=q
            if i!=j:routes[i,j]+=q
        for (i,j),q in routes.items():
            capacity=cap[i,j]+spare[i,j]*opts.get('peaks',0)
            if (i,j)==(opts.get('fromISO'),opts.get('toISO')):capacity*=opts['link']
            limit(q,capacity)
            weight=q*1.22+.35*max(0,q-.75*capacity)
            h+=weight*over[i,j][0];e+=weight*over[i,j][1]
        for i,j,v in back:
            limit(v,min(routes[i,j],routes[j,i]));limit(0,v)
            h-=.44*v*over[i,j][0];e-=.44*v*over[i,j][1]
        m=opts.get('match',True);t=opts.get('backhaul',False)
        h+=len(cap)*info*(m*6+t*18)/1e6;e+=len(cap)*info*(m*36+t*90)/1e6
        for (i,c),qty in output.items():
            fact=opts['supply'] if i==opts.get('source') else 1
            limit(qty,stock[i,c]['origin']*fact)
        return h,e,receipt,output
    for name,case in cases.items():
        a=case['result'];opts=case['parameters']
        for cert in a['certificate'].values():certify(cert)
        h,e,recv,prod=account([(f['origin'],f['dest'],f['crop'],f['kt']) for f in a['flows']],opts,[],1)
        for metric,val in [('hoursMh',h),('energyTJ',e)]:
            eq(val,a[metric]);eq(val,R['grain'][name][metric])
        limit(h,ref['hoursMh']*opts.get('budgetH',1));limit(e,ref['energyTJ']*opts.get('budgetE',1))
        shortage=0;ratios=[]
        for x in a['rows']:
            i=x['iso'];c=x['crop'];b=stock[i,c]
            eq(b['base'],regions[i]['fbs']['2023'][foods[c][0]]['food'])
            got=recv[i,c]+b['locked']
            eq(got,x['served']);eq(prod[i,c],x['output'])
            need=b['base']
            if 'reference' in opts:
                j=opts['reference'];need=stock[j,c]['base']*regions[i]['population']/regions[j]['population']
            eq(need,x['target']);shortage+=max(0,need-got);ratios.append(min(1,got/need))
        eq(shortage,a['shortKt']);eq(min(ratios),a['minShare'])
        if a['fairOpt']!=None:eq(min(ratios),a['fairOpt'])
    for mul,s in get('value')['experiments'].items():
        for k,x in s['runs'].items():
            h,e,q,_=account(x['quantities'],dict(match=k[0]=='1',backhaul=k[1]=='1'),x['reversedFlows'],float(mul))
            eq(h,x['hoursMh']);eq(e,x['energyTJ'])
            for key,b in stock.items():eq(q[key]+b['locked'],b['base'])
        for m in ['hoursMh','energyTJ']:
            base,route,back,both=[s['runs'][k][m] for k in ['00','10','01','11']]
            eq(base-both,R['mechanisms'][mul][m]['net'])
            eq(base-both,(base-route)+(base-back)+s['effects'][m]['interaction'])
    print('粮食',len(cases),'案 ×',len(edges),'条流量，另核 12 组机制与回程')
def life():
    allcases=get('living')
    for k,case in allcases.items():
        t=case['result'];c=t['country'];hours=workers=served=0
        for cert in t['cert']+[t['routeCert']]:certify(cert)
        for i,x in c.items():
            if x['groups'] and x['workers']:
                w=regions[i]['wdi']
                workers+=w['SL.TLF.TOTL.IN']['2023']*(1-w['SL.UEM.TOTL.ZS']['2023']/100)
                hours+=sum(a['h']*a['pop'] for a in x['groups'])
            if 'limit' not in x:continue
            eq(sum(a['fraction']*a['pop'] for a in x['groups']),x['fraction']*x['pop'])
            served+=x['fraction']*x['pop']
            for a in x['groups']:
                limit(0,a['fraction']);limit(a['fraction'],1)
                if k!='total':limit(t['floor'],a['fraction'])
            for m,b in x['limit'].items():
                if not t['pooled']:limit(x['actualUse'][m],b,.05)
                else:limit(x['meterUse'],x['limit']['power'],.05)
        for m in ('h','mj','power'):
            limit(sum(a['actualUse'][m] for a in c.values() if 'limit' in a),sum(a['limit'][m] for a in c.values() if 'limit' in a))
        eq(hours/(52*workers),R['life'][k]['weekly']);eq(served,R['life'][k]['served'])
    b=R['life']['flex']
    eq(b['weekly']+10*b['hoursPop']/b['workers'],R['life']['extra10']['weekly'])
    a=get('reality')['safe']['regions']
    c=allcases['flex']['result']['country']
    subset=[i for i in a if a[i]['hours']!=None and c[i].get('week')!=None]
    w=sum(c[i]['workers'] for i in subset)
    eq(sum(c[i]['workers']*a[i]['hours'] for i in subset)/w,R['hoursComparison']['observed'])
    eq(sum(c[i]['workers']*c[i]['week'] for i in subset)/w,R['hoursComparison']['trial'])
    for k,t in R['egyptAlternatives'].items():
        for cert in t['interval']['cert']:certify(cert)
        limit(t['interval']['lo'],t['chosen']);limit(t['chosen'],t['interval']['hi'])
    print('清单',len(allcases),'案，预算和人时通过')
def power():
    p=get('power');gas=get(I/'gas.json.gz')['units']
    rates={i:sum(a['2023']['fuel'])/sum(a['2023']['mwh']) for i,a in gas.items()}
    ref=median(rates.values())
    denom=unit=common=0
    for z in p['test']['cases']:
        i=z['id'];f=gas[i]['2024'];q=sum(f['mwh']);v=sum(f['fuel'])
        eq(v,z['actual']);eq(q*rates[i],z['forecast'])
        denom+=v;unit+=abs(q*rates[i]-v);common+=abs(q*ref-v)
    eq(unit/denom,R['validation']['fuel']['forecast']);eq(common/denom,R['validation']['fuel']['naive'])
    for key,x in p['cases'].items():
        for r in x['months']:
            m=r['month']
            plans=[a for a in x['plan'] if a['month']==m]
            eq(sum(a['mwh'] for a in plans),r['served'])
            eq(sum(a['rate']*a['mwh'] for a in plans),r['modelFuel'])
            eq(sum(gas[a['id']]['2023']['mwh'][m-1] for a in plans),r['short']+r['served'])
            limit(r['modelFuel'],r['actualFuel']*(.8 if key=='gas80' else 1))
            for a in plans:
                limit(0,a['mwh']);limit(a['mwh'],a['cap'])
                if a['id']==x['off']:eq(a['mwh'],0)
                if a['cap']>a['mwh']+1e-6:
                    for b in plans:
                        if b['mwh']>1e-6:limit(b['rate'],a['rate'])
            if r['short']>1e-4 and r['spareFuel']>1e-4:assert all(a['mwh']>=a['cap']-1e-6 for a in plans)
        for m in ['served','short','modelFuel']:eq(sum(v[m] for v in x['months']),R['power'][key][m])
    for k,x in get('household').items():
        eq(x['bill']*median(db['us']['POWER']['prices']),x['priceUSD'])
        eq(x['newService']+x['displaced'],x['bill'])
        eq(x['gas'],x['trial']['modelFuel']-x['base']['modelFuel'])
        eq(x['newService'],0 if k=='squeeze' else x['bill'])
    print('燃气',len(gas),'厂，跨年',len(p['test']['cases']),'厂，加供与挤占通过')
def forecasts():
    food=get('holdout')['rows']
    for k in ('trend','recent','average'):
        errors=[]
        for a in food:
            y=[regions[a['iso']]['fbs'][str(t)]['2901']['kcal'] for t in range(2021,2025)]
            errors.append(abs({'trend':1.5*y[2]-.5*y[0],'recent':y[2],'average':mean(y[:3])}[k]-y[-1]))
        eq(mean(errors),R['validation']['food'][k])
    q=get('access')['rows']
    for i,truth,prev,trend in q:
        w=regions[i]['wdi']['EG.ELC.ACCS.ZS']
        eq(truth,w['2024']);eq(prev,w['2023']);eq(trend,min(100,prev+max(0,prev-w['2018'])/5))
    eq(mean(abs(b-c) for i,b,a,c in q if a<100),R['access']['trendGap'])
    rows=get('value')['euro']['rows']
    for r in rows:
        eq(r['EUR'],r['price']*3500)
        if r['median']:eq(r['share'],r['EUR']/r['median'])
        if r['untaxed']!=None:eq(r['tax'],r['EUR']-3500*r['untaxed'])
    sample=[r for r in rows if r.get('mj') and r['median']]
    for key,field in [('income','median'),('energy','mj'),('labor','h'),('constant',None)]:
        residuals=[]
        for held in sample:
            pairs=[(log(x[field]) if field else 1,log(x['price'])) for x in sample if x!=held]
            x0,y0=[mean(u) for u in zip(*pairs)]
            beta=sum((x-x0)*(y-y0) for x,y in pairs)/sum((x-x0)**2 for x,y in pairs) if field else 0
            pred=exp(y0+beta*(log(held[field])-x0)) if field else exp(y0)
            residuals.append(abs(pred-held['price']))
        eq(mean(residuals),R['money'][key]['mae'])
    print('留出验证，供食',len(food),'通电',len(q),'电价',len(sample))
def paths():
    n=0
    for k,s in R['paths'].items():
        batch=get('paths-'+k);cases=batch['result']['members']
        for iso,a in cases.items():
            cap=batch['parameters'].get('migration',.5)*a['target']
            for method,x in a['paths'].items():
                n+=1
                for cert in x['cert']:certify(cert)
                eq(x['yearsServed'],sum(r['connected'] for r in x['series']))
                limit(x['yearsServed'],a['paths']['mix']['yearsServed'],max(1,a['target']*1e-6))
                for y,r in enumerate(x['series']):
                    eq(r['year'],y+2023);eq(r['missing']+r['connected'],a['target'])
                    eq(r['connected'],sum(p['people'] for p in x['projects'] if p['online']<=y),.001)
                    eq(r['construction'],sum(p['people'] for p in x['projects'] if p['start']<=y<p['online']),.001)
                    limit(r['moved'],cap,.01);eq(r['deliveredKwh'],600*r['connected'])
                    if method=='trend':limit(r['connected'],y*a['pace'],.1)
                    for m,v in a['limits'].items():limit(r['build'].get(m,0)+r['op'].get(m,0),v*1.000005,.01)
                for p in x['projects']:eq(p['online']-p['start'],{'stay':2,'poly':4,'city':3}[p['mode']])
        for method,val in s['world'].items():eq(val,sum(a['paths'][method]['series'][-1]['connected'] for a in cases.values()))
    print('逐期路径',n,'条，逐年预算、工期和人数通过')
def gas_balance(cases):
    """Reconcile the two issued tables and saved traces without importing the model."""
    zinc,acid,gas='ZINC_REFINERY','SMELTER_GAS_ACID','SO2_SMELTER_GAS'
    path,=[ROOT/p for p in S['files'] if p.endswith('l2_edges_v84_78_with_capital.csv')]
    for source in (path,path.with_name(path.name.replace('_with_capital',''))):
        with source.open(encoding='utf-8-sig',newline='') as f:
            rows=[r for r in csv.DictReader(f) if r['item_id']==gas or
                  (r['factory_id']==zinc and r['item_id']=='ACID_H2SO4')]
        supplies=[r for r in rows if r['matrix_role']=='B_PRODUCE' and r['item_id']==gas]
        inlet,=[r for r in rows if r['factory_id']==acid and r['item_id']==gas]
        order,=[r for r in rows if r['factory_id']==zinc and r['supplier_factory_id']==acid]
        assert len(supplies)==3 and {r['factory_id'] for r in supplies}==set(inlet['waste_eligible_source_factory_ids'].split('|'))
        def coefficient(factory,item,supplier,band):
            v,=[by[band] for i,u,k,by in db['process'][factory]['inputs']
                if (i,u,k)==(item,'kg',supplier)]
            return v
        for band,left in [('narrow',.897165),('mid',.93260875),('wide',.9672)]:
            col='value_'+band
            rates={r['factory_id']:float(r[col]) for r in supplies}
            for producer,rate in rates.items():
                if band=='mid':
                    value,=[float(v) for i,u,v,_ in db['products'][producer] if i==gas and u=='kg']
                else:value=db['gasOutputs'][producer][band]
                eq(value,rate,1e-12)
            eq(coefficient(zinc,'ACID_H2SO4',acid,band),float(order[col]),1e-12)
            eq(coefficient(acid,gas,None,band),float(inlet[col]),1e-12)
            demand=float(inlet[col])*float(order[col])
            eq(rates[zinc]-demand,left,1e-12)
        rates={r['factory_id']:float(r['value_mid']) for r in supplies}
        direct=cases[zinc]['smelterGas']['direct']
        eq(direct['producedKg'],rates[zinc],1e-12)
        eq(direct['requiredKg'],float(inlet['value_mid'])*float(order['value_mid']),1e-12)
        eq(direct['maxMatchedKg'],.06239125,1e-12)
        eq(direct['minUnplacedKg'],.93260875,1e-12)
        assert direct['confirmedTransferKg'] is None
        for key,case in cases.items():
            q={k:n for k,n,_ in case['activities']}
            output=sum(q.get(k,0)*v for k,v in rates.items())
            need=q.get(acid,0)*float(inlet['value_mid'])
            if not output and not need:
                assert case['smelterGas'] is None
                continue
            ledger=case['smelterGas']['chain']
            eq(ledger['producedKg'],output,1e-12)
            eq(ledger['requiredKg'],need,1e-12)
            eq(ledger['maxMatchedKg'],min(output,need),1e-12)
            eq(ledger['minUnplacedKg'],max(0,output-need),1e-12)
            eq(ledger['minShortKg'],max(0,need-output),1e-12)
            assert ledger['confirmedTransferKg'] is None
    assert cases[acid]['smelterGas']['chain']['minShortKg']>0
    print('运营、含资本两张原表与查询核对通过，锌单批中档至少有 932.60875 克二氧化硫待查去向')
def traces():
    cases=get('chain')
    gas_balance(cases)
    for k,a in cases.items():
        amounts={key:q for key,q,_ in a['activities']}
        rhs=defaultdict(float);rhs[k]=1.
        for j,q in amounts.items():
            r=db['process'][j];b=r['bands']['mid']
            for item,unit,supplier,values in r['inputs']:
                if supplier in db['process']:rhs[supplier]+=values['mid']*b['share']/b['ref']*q
        for j in db['process']:eq(rhs[j],amounts.get(j,0),1e-8)
    file=ROOT/'v5/全球交通底座-v4/全球交通现实底盘修订-v1/全球静态交通势能图-r64.html'
    signature=sha(file)
    for key,case in get('roads').items():
        a=case['result'];assert a['mapHash']==signature
        v=a['options'][0];t=case['parameters'].get('tonnes',100000)
        cost=5000*v['km']*(a['buildMJ']+2*a['renewMJ'])
        eq(cost,v['installedMJ']);eq(cost/(28*(a['base']-v['alternative'])),v['breakEvenTonnes'])
        for name,s in a['scenarios'].items():
            for z in s['series']:
                eq(z['old']+z['direct']+z['short'],t)
                eq(z['freightMJ'],z['old']*a['base']+z['direct']*v['alternative'])
                if z['year']<=2025:eq(z['direct'],0)
            eq(sum(z['worksMJ'] for z in s['series']),cost if name=='build' else 0)
    print('产品循环与道路建设账通过')
if __name__=='__main__':
    inputs();population();grain();life();power();forecasts();paths();traces()
    print('记录与算术复核通过。未证明现实可行性，未替代独立研究验收。')
