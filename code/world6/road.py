# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Screen an incremental last link against the measured r64 *model* field, never infer real traffic."""
import json,hashlib,zlib,base64,math
from functools import lru_cache
import numpy as np
from evidence import OLD,digest
from dispatch import distance
MAP=OLD/'全球交通底座-v4/全球交通现实底盘修订-v1/全球静态交通势能图-r64.html'
@lru_cache(1)
def field(port):
    if port not in ('global','shanghai'):raise ValueError('未知港口起点')
    text=MAP.read_text()
    s=text.index('id="atlas"')
    data=json.loads(text[text.index('{',s):text.index('</script>',s)])
    assert data['run']=='r64-patched' and data['grid']==[2900,7200,85,-180,.05]
    def packet(name):
        sha,raw=data['packets'][name]; b=zlib.decompress(base64.b64decode(raw))
        if hashlib.sha256(b).hexdigest()!=sha:raise ValueError('原交通场数据已变')
        return np.frombuffer(b,np.uint8)
    flags=packet(port+'_flags').reshape(2900,7200)
    d=packet(port).reshape(3,-1)
    costs=np.full(flags.shape,-1,np.int32)
    v=d[0].astype(np.int32)+d[1].astype(np.int32)*256+d[2].view(np.int8).astype(np.int32)*65536
    costs[flags!=0]=np.cumsum(v)
    flags=flags&7
    for r in data['samples']:
        at=r['r'],r['c']
        assert flags[at]==r[port+'_flag']
        if r[port]!=None:assert abs(costs[at]/10-r[port])<=.05001
    return flags,costs,digest(MAP)
def evaluate(db,lat=30.65,lon=114.55,port='global',tonnes=100000,capacity=200000,width=5.,terrain=1.3,rate=.65,years=30,lead=2,radius=35.,band='mid',energyBudget=1.,kg=100.):
    if not (-60<lat<=85 and -180<=lon<=180 and 1<=radius<=80 and 1<=lead<years<=60 and width>=1 and terrain>=1 and rate>0 and kg>0 and tonnes>0 and capacity>=0 and energyBudget>=0):raise ValueError('检查经纬度、建设年限、运量和造价条件')
    flags,fieldMJ,sha=field(port)
    r=int(round((85-lat)*20,9));c=int(round(((lon+180)%360)*20,9))%7200
    if flags[r,c] not in (1,2):raise ValueError('落点为水域或没有到港能耗估计。请换到附近陆地。')
    def point(i,j):return [-180+(j+.5)*.05,85-(i+.5)*.05]
    base=fieldMJ[r,c]/10
    build,renew=[db['process'][k]['bands'][band] for k in ['ROAD_BUILD','ROAD_RENEW_V42']]
    options=[];dr=math.ceil(radius/5.5)+1;dc=math.ceil(dr/math.cos(math.radians(lat)))+2
    for i in range(max(0,r-dr),min(2900,r+dr+1)):
        for j0 in range(c-dc,c+dc+1):
            j=j0%7200
            if (r,c)==(i,j) or flags[i,j]!=1:continue
            km=distance(point(r,c),point(i,j))
            if km>radius:continue
            # Reject straight connections over known water/unresolved cells. Subcell obstacles are still unknown.
            n=max(abs(i-r),abs(j0-c))*4
            if any(flags[round(r+(i-r)*p/n),round(c+(j0-c)*p/n)%7200] not in (1,2) for p in range(n+1)):continue
            length=km*terrain
            new=fieldMJ[i,j]/10+rate*length
            if new>=base:continue
            area=length*1000*width
            cost=area*(build['mj']+((years-lead-1)//12)*renew['mj'])
            h=area*(build['h']+((years-lead-1)//12)*renew['h'])
            gain=base-new
            direct=min(tonnes,capacity,base*tonnes*energyBudget/new)
            possible=min(tonnes,direct+(base*tonnes*energyBudget-direct*new)/base)
            options.append(dict(available=possible,start=point(i,j),km=length,upstream=fieldMJ[i,j]/10,alternative=new,
                installedMJ=cost,installedH=h,breakEvenTonnes=cost/(gain*(years-lead)),netMJ=min(tonnes,capacity)*gain*(years-lead)-cost))
    options.sort(key=lambda a:(-round(a['available'],6),a['installedMJ']-(years-lead)*min(tonnes,capacity,base*tonnes*energyBudget/a['alternative'])*(base-a['alternative'])))
    best=options[0] if options else None
    scenarios={}
    # The freight quota is distinct from the construction account. Existing routes have no observed capacity ceiling.
    for choice in ['keep','build']:
        if choice=='build' and not best:continue
        series=[]
        for y in range(1,years+1):
            on=choice=='build' and y>lead
            quota=base*tonnes*energyBudget
            direct=min(tonnes,capacity,quota/best['alternative']) if on else 0.
            rest=quota-(direct*best['alternative'] if on else 0.)
            old=tonnes-direct if base==0 else max(0,min(tonnes-direct,rest/base))
            m2=best['km']*1000*width if choice=='build' else 0.
            events=1 if on and y>lead+1 and (y-lead-1)%12==0 else 0
            def charge(key):return m2*(build[key]/lead if y<=lead else renew[key]*events)
            series.append(dict(year=2023+y,old=old,direct=direct,short=max(0,tonnes-direct-old),delivered=(old+direct)*1000/kg,
                freightMJ=old*base+(direct*best['alternative'] if on else 0.),worksMJ=charge('mj'),worksH=charge('h')))
        scenarios[choice]=dict(series=series,totalMJ=sum(t['freightMJ']+t['worksMJ'] for t in series),tonnes=sum(t['direct']+t['old'] for t in series))
    return dict(inputPoint=[lon,lat],center=point(r,c),port=port,base=base,flag=int(flags[r,c]),mapHash=sha,options=options,
                scenarios=scenarios,buildMJ=build['mj'],renewMJ=renew['mj'],band=band)
