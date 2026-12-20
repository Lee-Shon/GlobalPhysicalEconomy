# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Live regression tests, separate from the arithmetic checks in verify.py."""
from app import World,encode,Chain
from pathlib import Path
from collections import Counter
import json,sys,math
if not __debug__:raise RuntimeError('请勿关闭断言')
def check_smelter(db):
    from smelter import GAS, ACID, match
    from copy import deepcopy
    zinc='ZINC_REFINERY'
    # Independent arithmetic from the issued tables. Do not fit the order to the outlet.
    for band,grams,order,rate in [('narrow',940,65,.659),('mid',995,92.5,.6745),('wide',1050,120,.69)]:
        model=Chain(db,band)
        for qty in (1,10):
            g=model.trace(zinc,qty)['smelterGas']
            d=g['direct']
            for field,v in [('producedKg',grams),('requestedAcidKg',order),('maxMatchedKg',order*rate),
                            ('minUnplacedKg',grams-order*rate),('minShortKg',0)]:
                assert math.isclose(d[field],v*qty/1000,abs_tol=1e-12),(field,d)
            assert d['confirmedTransferKg'] is None
        for key in ('COPPER_SMELTER','LEAD_SMELTER'):
            d=model.trace(key)['smelterGas']['direct']
            assert d['producedKg']==d['minUnplacedKg']>0 and d['maxMatchedKg']==0
        assert model.trace(ACID)['smelterGas']['chain']['minShortKg']>0
    for gross,need,used,left,short in [(0,1,0,0,1),(1,0,0,1,0),(1,1,1,0,0),
                                        (2,1,1,1,0),(1,2,1,0,1)]:
        t=match({'a':gross*.5,'b':gross*.5},2*need,.5)
        assert (t['maxMatchedKg'],t['minUnplacedKg'],t['minShortKg'])==(used,left,short)
    # Repeat the original failure experiment, changing only one output.
    probe=dict(db,products=deepcopy(db['products']))
    gas,=[v for v in probe['products'][zinc] if v[0]==GAS]
    before=Chain(db)
    for value in ('0','0.01'):
        gas[2]=value
        after=Chain(probe)
        d=after.trace(zinc)['smelterGas']['direct']
        assert d['maxMatchedKg']==float(value) and d['minUnplacedKg']==0
        assert math.isclose(d['minShortKg'],.06239125-float(value))
        assert math.isclose(d['maxSupportedAcidKg'],float(value)/.6745)
        for key in (zinc,'TELECOM_SMARTPHONE'):
            a,b=before.trace(key),after.trace(key)
            assert a['totals']==b['totals'] and a['raw']==b['raw']
            assert a['smelterGas']['chain']['producedKg']>b['smelterGas']['chain']['producedKg']
    # Removing the direct order must leave the entire output unplaced.
    probe=dict(db,process=dict(db['process']))
    p=probe['process'][zinc]=deepcopy(db['process'][zinc])
    p['inputs']=[r for r in p['inputs'] if r[2]!=ACID]
    d=Chain(probe).trace(zinc)['smelterGas']['direct']
    assert d['minUnplacedKg']==.995 and d['requiredKg']==0
    print('冶炼气三档、订单放大、无接收、气源不足和多厂共用通过',flush=True)

def exercise():
    w=World()
    check_smelter(w.db)
    for iso in w.db['regions']:
        data=w.call('place',dict(iso=iso))
        assert data['raw']['iso3']==iso
        encode(data)
    for area in {x['area'] for x in w.gas.values()}:
        a=w.call('gas',dict(area=area))
        encode(a)
        assert all(p['cap']>=p['mwh']>=0 for p in a['solved']['plan'])
    print('地区与电厂',len(w.db['regions']),len(w.gas),flush=True)
    for band in ['mid','narrow','wide']:
        a=Chain(w.db,band)
        largest=0.
        for k in a.keys:
            x=a.trace(k)
            assert x['item'] and x['unit']
            assert all(n>=0 for _,n,_ in x['activities'])
            assert x['scaledDiff']<=1e-8
            g=x['smelterGas']
            if g:
                ledger=g['chain']
                total=sum(row[2] for row in x['raw'] if row[0]=='SO2_SMELTER_GAS')
                assert math.isclose(total,ledger['requiredKg'])
                assert math.isclose(sum(ledger['sourcesKg'].values()),ledger['maxMatchedKg']+ledger['minUnplacedKg'])
                assert math.isclose(total,ledger['maxMatchedKg']+ledger['minShortKg'])
                assert min(ledger['minUnplacedKg'],ledger['minShortKg'])==0 and ledger['confirmedTransferKg'] is None
            largest=max(largest,x['scaledDiff'])
            encode(x)
        print(band,len(a.keys),'最大尺度化误差',largest,flush=True)
    for m,p in [('chain',dict(process='UNKNOWN')),('grain',dict(fromISO='EGY',toISO='EGY')),
                ('living',dict(reserve=1.0)),('future',dict(iso='KEN',years=1)),
                ('road',dict(lat=0,lon=-145)),('value',dict(bill=5,info=1,band='mid'))]:
        try:w.call(m,p)
        except ValueError:continue
        raise AssertionError((m,p))
    for m,p in [('living',dict(hours=0,flex=True)),('future',dict(iso='KEN',budget=0))]:
        x=w.call(m,p)
        assert (x['totals']['served'] if m=='living' else x['paths']['mix']['yearsServed'])<1
    alt=w.call('chain',dict(process='RICE_MILL',qty=2))
    pin=alt['routes'][0]['a']
    changed=w.call('chain',dict(process='RICE_MILL',qty=2,off=pin))
    assert all(pin not in [r['a'],r['b']] for r in changed['routes'])
    for place in ['IND','TCD','EGY','FRA']:
        r=w.call('living',dict(focus=place,skills=True,flex=True,pooled=True))
        assert r['interval']['lo']-1e-6<=r['country'][place]['fraction']<=r['interval']['hi']+1e-6
    print('边界输入、零资源限制、厂址排除及替代解区间检查通过')
def replay(path):
    # Only read recorded module and parameter values. No executable content is loaded.
    packet=json.loads(Path(path).read_text())
    w=World()
    if w.source['worldSHA256']!=packet['source']:raise ValueError('输入版本不同')
    if packet['module'] not in {'place','living','future','road','value','grain','chain','gas','source'}:raise ValueError('未知页签')
    result=json.loads(encode(w.call(packet['module'],packet['parameters'])))
    def compare(a,b):
        if isinstance(a,dict):
            assert isinstance(b,dict) and a.keys()==b.keys()
            for k in a:compare(a[k],b[k])
        elif isinstance(a,list):
            assert isinstance(b,list) and len(a)==len(b)
            for x,y in zip(a,b):compare(x,y)
        elif type(a) in (float,int):assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8)
        else:assert a==b
    compare(result,packet['result'])
    print('按记录中的参数重算，结果与导出文件一致。',packet['module'])
if __name__=='__main__':
    if len(sys.argv)==1:exercise()
    else:replay(sys.argv[1])
