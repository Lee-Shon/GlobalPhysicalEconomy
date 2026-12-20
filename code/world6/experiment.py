# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Rebuild saved scenarios using public solver functions. Results are not used to fit inputs."""
from pathlib import Path
import numpy as np
import statistics,json,sys,itertools
from collections import defaultdict
from evidence import load,read,DATA,DIR,store,digest
from living import observations,life
from dispatch import network,solve
from future import future
from money import valuation,household
from plants import redispatch,heldout
from chain import Chain
from road import evaluate
from time import perf_counter
def mechanisms(db,net,info=1,band='mid',audit=False):
    runs={}
    for m,b in itertools.product([False,True],repeat=2):
        # Sufficient slack to observe management overruns rather than mislabel lower deliveries as savings.
        r=solve(db,net,match=m,backhaul=b,info=info,band=band,budgetH=2.,budgetE=2.,goal='joint',detail=audit)
        if not r['comparable']:raise ArithmeticError('服务未对齐')
        runs[str(int(m))+str(int(b))]={k:r[k] for k in ('hoursMh','energyTJ','pairedKt','extraHoursMh','extraTJ','shortKt','certificate')}
        if audit:
            saved=runs[str(int(m))+str(int(b))]
            saved['quantities']=[[a['origin'],a['dest'],a['crop'],a['kt']] for a in r['flows']]
            saved['reversedFlows']=r['reversedFlows']
    effects={}
    for field in ('hoursMh','energyTJ'):
        base,route,back,both=[runs[k][field] for k in ('00','10','01','11')]
        effects[field]=dict(base=base,net=base-both,route=base-route,returnMatch=base-back,
            interaction=route+back-base-both,routeShare=(base-route+back-both)/2,returnShare=(base-back+route-both)/2)
    return dict(runs=runs,effects=effects)
def forecast(db):
    # One-step forecast of 2024 national food availability from 2021-23. No 2024 observations used to train.
    tests=[]
    for k,r in db['regions'].items():
        if not r['population']:continue
        a=[r['fbs'].get(str(y),{}).get('2901',{}).get('kcal') for y in range(2021,2025)]
        if None in a:continue
        tests.append(dict(iso=k,actual=a[3],recent=a[2],trend=a[2]+(a[2]-a[0])/2,average=statistics.mean(a[:3])))
    return dict(n=len(tests),mae={k:statistics.mean(abs(r[k]-r['actual']) for r in tests) for k in ('recent','trend','average')},rows=sorted(tests,key=lambda r:-abs(r['actual']-r['trend'])))
def paths_world(db,**options):
    sums=defaultdict(lambda:defaultdict(lambda:defaultdict(float)))
    gaps=[];pop=0;members={}
    for iso,r in db['regions'].items():
        if not r['population']:continue
        try:f=future(db,iso,**options)
        except ValueError as exc:
            if '缺通电率' not in str(exc):raise
            gaps.append([iso,r['population']]);continue
        pop+=r['population']
        members[iso]=f
        for k,path in f['paths'].items():
            for z in path['series']:
                t=sums[k][z['year']]
                for field in ['connected','construction','moved','missing','deliveredKwh']:t[field]+=z[field]
                for field in ['h','mj','power','road','pv']:
                    for phase in ['build','op']:t[phase+'_'+field]+=z[phase].get(field,0)
    return dict(coverage=pop,gaps=gaps,series=sums,members=members)
def chain_examples(db):
    chain=Chain(db)
    return {k:chain.trace(k) for k in ['SCHOOL','TELECOM_SMARTPHONE','RICE_MILL','PV_BUILD_V43','ZINC_REFINERY','SMELTER_GAS_ACID']}

def run():
    db=load();net=network(db);units=read(DATA/'gas.json.gz')['units']
    def save(k,data):
        store(DIR/(k+'.json.gz'),data)
    stat=observations(db);alt=observations(db,True)
    save('reality',dict(safe=stat,basic=alt))
    summary={'world':stat['world'],'basic':alt['world'],'missing':stat['missing'],'quantiles':stat['quantiles']}
    dispatch={};summary['grain']={}
    shock=dict(fromISO='RUS',toISO='EGY',link=0.)
    options={'asMatched':dict(match=False),'energy':{},'labor':dict(goal='hours'),'balanced':dict(goal='joint'),
        'closure':shock,'protected':dict(**shock,goal='fair'),'priorPeaks':dict(**shock,goal='fair',peaks=1.),
        'shortLabor':dict(budgetH=.85,goal='fair'),'sourceLoss':dict(source='USA',supply=.5,goal='fair'),
        'reference':dict(reference='FRA',goal='fair')}
    for k,kw in options.items():
        s=solve(db,net,**kw)
        dispatch[k]=dict(parameters=kw,result=s)
        summary['grain'][k]={a:b for a,b in s.items() if a not in ['flows','rows','duals','certificate','reversedFlows']}
    save('dispatch',dispatch)
    rawNet=network(db,quarantine=False)
    summary['balanceSensitivity']={str(strict):dict(locked=sum(n['locked'] for n in graph[0].values()),savings=mechanisms(db,graph)['effects'],closure=solve(db,graph,**shock,goal='fair',detail=False)['shortKt']) for strict,graph in [(False,rawNet),(True,net)]}
    print('food done',flush=True)
    mix={};summary['life']={}
    scenarios={'exact':{},'flex':dict(flex=True),'skills':dict(flex=True,skills=True),'narrow':dict(flex=True,band='narrow'),
        'wide':dict(flex=True,band='wide'),'extra10':dict(flex=True,extraWork=10.),'extra20':dict(flex=True,extraWork=20.),
        'ample':dict(flex=True,level='abundant'),'france':dict(reference='FRA',flex=True),'shock':dict(flex=True,shock=shock),
        'total':dict(flex=True,goal='total'),'pooled':dict(flex=True,pooled=True),'noGrain':{'net':None}}
    for k,kw in scenarios.items():
        s=life(db,**{'net':net,**kw});mix[k]=dict(parameters=kw,result=s)
        summary['life'][k]=dict(**s['totals'],floor=s['floor'],linked=s['linkedRegions'],missingFood=len(s['missingFood']))
    save('living',mix)
    tie={}
    for name,over in [('base',{}),('closed',shock)]:
        s=life(db,net=net,flex=True,shock=over,focus='EGY')
        tie[name]=dict(chosen=s['country']['EGY']['fraction'],interval=s['interval'],served=s['totals']['served'])
    summary['egyptAlternatives']=tie
    print('living done',flush=True)
    comparable={i:dict(workers=a['workers'],observed=a['hours'],trial=mix['flex']['result']['country'][i]['week']) for i,a in stat['regions'].items() if a['hours'] is not None and mix['flex']['result']['country'][i].get('week') is not None}
    w=sum(a['workers'] for a in comparable.values())
    summary['hoursComparison']=dict(n=len(comparable),workers=w,**{k:sum(a['workers']*a[k] for a in comparable.values())/w for k in ('observed','trial')})
    controls={str(i):mechanisms(db,net,info=i,audit=True) for i in (1,10,100)}
    summary['mechanisms']={i:r['effects'] for i,r in controls.items()}
    prices=valuation(db,inputs=db['pay']);save('value',dict(euro=prices,experiments=controls))
    summary['money']=prices['tests']
    save('household',{name:household(db,units,{},**args) for name,args in [('normal',{}),('squeeze',dict(gas=.8)),('off',dict(off='55656'))]})
    check=heldout(units);food=forecast(db)
    plants={k:redispatch(units,**v) for k,v in [('ciso',{}),('off',dict(off='55656')),('gas80',dict(gas=.8)),('monthly',dict(perfect=True))]}
    save('power',dict(cases=plants,test=check))
    summary['power']={k:r['totals'] for k,r in plants.items()}
    summary['validation']=dict(fuel=check['errors'],n=check['n'],food=food['mae'],foodN=food['n'])
    save('holdout',food)
    simulations={'central':{},'remote':dict(incidence='far',migration=1.),'thin':dict(incidence='far',migration=1.,road=1.,scale=.1),
                 'lowMove':dict(migration=.05),'fullMove':dict(migration=1.)}
    summary['paths']={}
    for name,args in simulations.items():
        out=paths_world(db,**args)
        save('paths-'+name,dict(parameters=args,result=out))
        summary['paths'][name]=dict(coverage=out['coverage'],n=len(out['members']),world={k:series[2038]['connected'] for k,series in out['series'].items()},
            kenya={k:v['yearsServed'] for k,v in out['members']['KEN']['paths'].items()})
        print('future',name,flush=True)
    rng=np.random.default_rng(20261213)
    sensitivity=[]
    for _ in range(100):
        v=rng.uniform(.8,1.2,size=6)
        kw=dict(road=.1*v[0],budget=.01*v[1],scale=v[2],solar=1450*v[3],kwh=600*v[4],maintenance=v[5],incidence='far',migration=1.)
        r=future(db,'KEN',**kw);sensitivity.append(dict(options=kw,years={k:v['yearsServed'] for k,v in r['paths'].items()}))
    save('sensitivity',dict(seed=20261213,kenya=sensitivity))
    summary['kenyaStayVsPoly']=sum(int(r['years']['stay']>r['years']['poly']) for r in sensitivity)
    save('chain',chain_examples(db))
    roads={}
    for i,kw in {'mid':{},'busy':dict(tonnes=200000),'ration':dict(energyBudget=.8),'kenya':dict(lat=-1.28,lon=36.82),'peru':dict(lat=-14.095,lon=-72.322)}.items():
        roads[i]=dict(parameters=kw,result=evaluate(db,**kw))
    save('roads',roads)
    summary['roads']={k:dict(base=x['result']['base'],candidate=x['result']['options'][:1]) for k,x in roads.items()}
    powerSeries=[(i,[a.get(str(t)) for t in (2018,2023,2024)]) for i,r in db['regions'].items() if r['population'] for a in [r['wdi'].get('EG.ELC.ACCS.ZS',{})]]
    items=[[i,t,b,min(100,b+max(0,b-a)/5)] for i,(a,b,t) in powerSeries if None not in (a,b,t)]
    summary['access']={'n':len(items),'gapN':sum(x[2]<100 for x in items)}
    for name,idx in [('frozen',2),('trend',3)]:
        for group,cond in [('All',lambda x:True),('Gap',lambda x:x[2]<100)]:
            summary['access'][name+group]=statistics.mean(abs(x[1]-x[idx]) for x in items if cond(x))
    save('access',dict(columns=['iso','actual','frozen','trend'],rows=items))
    summary['hashes']={p.name:digest(p) for p in DIR.glob('*.json.gz')}
    summary['model']={p.name:digest(p) for p in Path(__file__).parent.glob('*.py') if p.stem in ['living','evidence','extract','future','dispatch','spatial','money','chain','smelter','experiment','plants','road']}
    (DIR/'results.json').write_text(json.dumps(summary,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
if __name__=='__main__':run()
