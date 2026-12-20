# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Offline loopback interface. No uploads, no external requests, no filesystem API."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import json,sys,webbrowser,math,time,traceback,argparse
from evidence import load,DATA,DIR,read,digest
from chain import Chain
from living import observations,life
from dispatch import network,solve
from plants import redispatch
from future import future
from money import valuation,household
from road import evaluate
from experiment import mechanisms,paths_world
HERE=Path(__file__).parent
def validate(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k in ('lat','lon') and isinstance(v,(float,int)) and -180<=v<=180:continue
            validate(v)
    elif isinstance(x,str):
        if len(x)>180:raise ValueError('输入过长')
    elif not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=1e10:raise ValueError('请使用非负有限数')
class World:
    def __init__(self):
        self.db=load();self.net=network(self.db);self.gas=read(DATA/'gas.json.gz')['units']
        self.obs={v:observations(self.db,v) for v in (False,True)}
        self.names=read(HERE/'zh.json')
        self.source=read(DIR/'sources.json')
        if digest(DATA/'world.json.gz')!=self.source['worldSHA256']:raise ValueError('输入散列已变，请重建')
        self.summary=read(DIR/'results.json')
        for k,h in self.source['files'].items():
            if k.startswith('v6/inputs/') and digest(DIR.parent/k)!=h:raise ValueError('输入文件已变 '+k)
        for k,h in self.summary['model'].items():
            if digest(HERE/k)!=h:raise ValueError('计算程序已变，请复算冻结批次 '+k)
    def call(self,key,p):
        validate(p)
        d=self.db
        if key=='start':
            return dict(names=self.names,points={i:r['geo']['center'] for i,r in d['regions'].items() if r['geo']},
                area={i:[v['area'],v['name'],v['MW']] for i,v in self.gas.items()},
                processes={k:[r['item'],r['unit']] for k,r in d['process'].items()},
                pairs=sorted([[i,j,v] for (i,j),v in self.net[2].items()],key=lambda a:-a[2]),
                review=self.summary,hash=self.source['worldSHA256'])
        if key=='place':
            iso=p['iso'];r=d['regions'][iso]
            a=self.obs[p.get('basic',False)]
            return dict(raw=r,observation=a['regions'].get(iso),world=a['world'],missing=a['missing'],quantiles=a['quantiles'],
                distribution={i:[v['joint']['lower'],v['joint']['upper'],v['joint']['complete'],v['pop']] for i,v in a['regions'].items()},
                trade=sorted([x for x in d['links'] if iso in x[:2] and x[3]=='2023'],key=lambda x:-x[4]),
                pins=[v for v in d['pins'].values() if v['country_iso3']==iso])
        if key=='grain':
            if not 0<p.get('target',1)<=5:raise ValueError('请使用 0–5 倍之间的正目标')
            return solve(d,self.net,**p)
        if key=='living':
            if p.get('hours',0)>168:raise ValueError('一周不超过 168 小时')
            if p.get('shock',{}).get('fromISO') and (p['shock']['fromISO'],p['shock']['toISO']) not in self.net[2]:raise ValueError('找不到这条通道')
            return life(d,net=self.net,**p)
        if key=='chain':return Chain(d,p.get('band','mid')).trace(p['process'],p.get('qty',1.),p.get('off',''))
        if key=='gas':
            args={k:v for k,v in p.items() if k!='bill'}
            return dict(solved=redispatch(self.gas,**args),service=household(d,self.gas,args,bill=p.get('bill',3500)),
                        facilities=[v for v in self.gas.values() if v['area']==p['area']])
        if key=='value':
            return dict(prices=valuation(d,p['bill'],p['band'],inputs=d['pay']),effects=mechanisms(d,self.net,p['info'],p['band']))
        if key=='future':
            if p['iso']=='WORLD':
                out=paths_world(d,**{k:v for k,v in p.items() if k!='iso'})
                return {k:v for k,v in out.items() if k!='members'}
            return future(d,**p)
        if key=='road':return evaluate(d,**p)
        if key=='source':return self.source
        raise ValueError('未知计算')
def encode(data):
    return json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'),default=lambda v:v.item()).encode()
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data,mime='application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'")
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers();self.wfile.write(data)
    def allowed(self):
        h='127.0.0.1:'+str(self.server.server_port)
        return self.headers.get('Host')==h and self.headers.get('Origin','http://'+h)=='http://'+h
    def do_GET(self):
        if not self.allowed():return self.reply(403,b'{}')
        files={'/':('index.html','text/html'),'/ui.js':('ui.js','text/javascript'),'/style.css':('style.css','text/css')}
        if self.path not in files:return self.reply(404,b'{}')
        name,kind=files[self.path];self.reply(200,(HERE/name).read_bytes(),kind+'; charset=utf-8')
    def do_POST(self):
        if not self.allowed() or self.headers.get('Content-Type')!='application/json':return self.reply(403,b'{}')
        try:
            now=time.monotonic();size=int(self.headers['Content-Length'])
            if not 0<size<=8192:raise ValueError('参数长度无效')
            p=json.loads(self.rfile.read(size));key=self.path[1:]
            result=self.server.world.call(key,p)
            data=encode(dict(parameters=p,module=key,result=result,seconds=round(time.monotonic()-now,4),source=self.server.world.source['worldSHA256']))
        except Exception as exc:
            traceback.print_exc();return self.reply(400,encode(dict(error=str(exc))))
        self.reply(200,data)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=0);parser.add_argument('--no-browser',action='store_true')
    a=parser.parse_args()
    with HTTPServer(('127.0.0.1',a.port),Handler) as server:
        server.world=World()
        url='http://127.0.0.1:%s/'%server.server_port
        print('模型已就绪。关闭此终端或按 Control+C 结束。浏览器地址',url,flush=True)
        if not a.no_browser:webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
