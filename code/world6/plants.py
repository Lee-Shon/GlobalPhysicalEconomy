# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Cross-check dispatch with actual US gas units. 2024 rows only used after solving."""
from extract import DATA,store,digest
from collections import defaultdict, Counter
import calendar,io,zipfile,json,statistics
def sheet(p,match):
    import openpyxl
    z=zipfile.ZipFile(p)
    src=next(k for k in z.namelist() if match in k)
    w=openpyxl.load_workbook(io.BytesIO(z.read(src)),read_only=True,data_only=True)
    return w.worksheets[0].iter_rows(values_only=True)
def extract():
    gen=DATA/'eia860-2023.zip'
    plants={};capacity=defaultdict(float);exclude=set()
    it=sheet(gen,'3_1_Generator')
    next(it);head=next(it);assert head[17]=='Summer Capacity (MW)' and head[33]=='Energy Source 1'
    for row in it:
        k=str(row[2])
        if row[33]!='NG' or row[23]!='OP' or row[29]!='N' or not isinstance(row[17],(float,int)) or not isinstance(row[18],(float,int)) or row[26]>=2023:
            exclude.add(k);continue
        capacity[k]+=min(row[17],row[18])
    it=sheet(gen,'2___Plant')
    next(it);head=next(it)
    assert head[12]=='Balancing Authority Code'
    for r in it:
        k=str(r[2])
        if capacity[k]<=0 or k in exclude or not str(r[12] or '').strip():continue
        plants[k]=dict(id=k,name=r[3],state=r[6],lat=r[9],lon=r[10],area=str(r[12]).strip(),MW=capacity[k])
    meta={gen.name:digest(gen)}
    for yr in [2023,2024]:
        p=DATA/f'eia923-{yr}.zip';meta[p.name]=digest(p)
        it=sheet(p,'Schedules_2_3_4_5')
        for _ in range(6):head=next(it)
        assert head[67].startswith('Elec_MMBtu') and head[79].startswith('Netgen')
        reject=set()
        for r in it:
            k=str(r[0])
            if k not in plants:continue
            if r[1]!='N' or r[14]!='NG' or r[16]!=plants[k]['area'] or r[17]!='M':
                reject.add(k);continue
            a=plants[k].setdefault(str(yr),{'fuel':[0.]*12,'mwh':[0.]*12})
            for j in range(12):
                for name,base in [('fuel',67),('mwh',79)]:
                    q=r[base+j]
                    if isinstance(q,(float,int)):a[name][j]+=q
                    else:reject.add(k)
        for k in reject:plants[k].pop(str(yr),None)
    selected={}
    for k,r in plants.items():
        if '2023' not in r:continue
        a=r['2023']
        if min(a['mwh'])<0 or sum(a['mwh'])<=0:continue
        heat=sum(a['fuel'])/sum(a['mwh'])
        if not 3.412<=heat<=30:continue
        if any(q>r['MW']*calendar.monthrange(2023,m+1)[1]*24+1e-6 for m,q in enumerate(a['mwh'])):continue
        r['heat']=heat; selected[k]=r
    print(len(selected),Counter(p['area'] for p in selected.values()).most_common(10),sum(sum(i['2023']['mwh']) for i in selected.values()))
    assert selected
    store(DATA/'gas.json.gz',dict(units=selected,source=meta))
if __name__=='__main__':extract()

def redispatch(units, area='CISO', off='', gas=1., demand=1., observed=True,perfect=False,additional=0.):
    """Annual heat rate estimated ex post (perfect=True uses that month's fuel).
    Preserve observed gas per month as upper bound. Energy balance solves ordered merit stack exactly.
    """
    fleet={k:v for k,v in units.items() if v['area']==area}
    if not fleet or (off and off not in fleet):raise ValueError('请在同一平衡区内选择机组')
    months=[];plan=[]
    for m in range(12):
        hours=24*calendar.monthrange(2023,m+1)[1]
        gen=heat=0.;offers=[]
        for k,r in fleet.items():
            q=r['2023']['mwh'][m];e=r['2023']['fuel'][m];gen+=q;heat+=e
            peak=max(value/(24*calendar.monthrange(2023,i+1)[1]) for i,value in enumerate(r['2023']['mwh']))
            cap=min(peak,r['MW'])*hours if observed else r['MW']*hours
            rate=e/q if perfect and q>0 and e/q>=3.412 else r['heat']
            offers.append((rate,k,0 if k==off else cap,q))
        need=gen*demand+additional/12;fuel=heat*gas;remaining=need;cost=0.;shadow=None
        for rate,k,limit,q in sorted(offers):
            v=max(0.,min(remaining,fuel/rate,limit))
            plan.append(dict(id=k,month=m+1,base=q,mwh=v,cap=limit,rate=rate,mmbtu=v*rate))
            remaining=max(0,remaining-v);cost+=v*rate;fuel=max(0,fuel-v*rate)
            if shadow==None and limit-v>1e-6:shadow=rate
        # Exchange argument: every cheaper plant must be full whenever a dearer one runs.
        used=[v['rate'] for v in plan[-len(fleet):] if v['mwh']>1e-6]
        assert not used or shadow==None or max(used)<=shadow+1e-6
        months.append(dict(month=m+1,base=gen,requested=need,served=need-remaining,short=remaining,actualFuel=heat,modelFuel=cost,
            spareFuel=fuel,additionalMMBtu=shadow if shadow and fuel>=shadow and remaining<1e-6 else None))
    totals={x:sum(row[x] for row in months) for x in ('base','requested','served','short','actualFuel','modelFuel')}
    totals['comparable']=totals['short']<1e-4 and demand==1 and not additional
    return dict(area=area,off=off,units=len(fleet),months=months,plan=plan,totals=totals)
def heldout(units):
    ref=statistics.median(a['heat'] for a in units.values())
    tests=[]
    for k,r in units.items():
        if '2024' not in r:continue
        q=sum(r['2024']['mwh']);fuel=sum(r['2024']['fuel'])
        if min(q,fuel)<=0:continue
        tests.append(dict(id=k,MWh=q,actual=fuel,forecast=q*r['heat'],naive=q*ref))
    denom=sum(a['actual'] for a in tests)
    return dict(n=len(tests),median=ref,errors={key:sum(abs(a[key]-a['actual']) for a in tests)/denom for key in ('forecast','naive')},
        cases=sorted(tests,key=lambda a:-abs(a['actual']-a['forecast'])))
