# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Run on desktop with pyarrow, scipy and numpy. Output one JSON document to stdout."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
import scipy

def xyz(tbl):
    lat, lon = [np.deg2rad(np.asarray(tbl[c],float)) for c in ('lat','lon')]
    return np.column_stack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])

def read(root):
    files=sorted(root.glob("cells_*.parquet"))
    assert files and len(files)==243
    cities=pq.read_table(root/'settlements_wup2025.parquet')
    cxyz=xyz(cities)
    labels=np.asarray(cities['iso3'])
    sizes=np.asarray(cities['wup_population_2025_nonadditive'],float)
    climate=pq.read_table(root/'climate_2023.parquet',columns=['climate_id','hdd_annual','cdd_annual'])
    ids=np.asarray(climate['climate_id'])
    days=np.full((2,max(ids)+1),np.nan)
    for j,f in enumerate(['hdd_annual','cdd_annual']):days[j,ids]=climate[f]
    out={}
    for file in files:
        iso=file.stem.split('_')[-1]
        mask=np.where(labels==iso)[0]
        tree=cKDTree(cxyz[mask]) if mask.size else None
        groups=np.zeros((5,6))
        center=np.zeros(3)
        for b in pq.ParquetFile(file).iter_batches(250000,columns=['lon','lat','population','climate_id']):
            x=xyz(b); p=np.asarray(b['population'],float)
            assert (p>0).all()
            center+=(x*p[:,None]).sum(axis=0)
            if tree:
                distance=12742*np.arcsin(np.minimum(1,tree.query(x,workers=3)[0]/2))
                category=np.searchsorted([10,30,100],distance,side='right')
            else:
                distance=np.zeros(len(p));category=np.full(len(p),4)
            h,c=days[:,np.asarray(b['climate_id'])]
            ok=np.isfinite(h+c)
            for i,w in enumerate([np.ones(len(p)),p,p*distance,np.where(ok,p*h,0),np.where(ok,p*c,0),p*ok]):
                groups[:,i]+=np.bincount(category,weights=w,minlength=5)
        origin=[np.rad2deg(np.arctan2(center[1],center[0])),np.rad2deg(np.arctan2(center[2],np.hypot(*center[:2])))]
        top=mask[np.argsort(-sizes[mask])[:5]]
        hubs=[{k:cities[k][int(n)].as_py() for k in ['name','lon','lat','wup_population_2025_nonadditive']} for n in top]
        out[iso]=dict(center=origin,hubs=hubs,groups=[dict(bin=i,cells=int(a),pop=p,km=d/p if i!=4 else None,hdd=h/t if t else None,cdd=c/t if t else None,climatePop=t) for i,(a,p,d,h,c,t) in enumerate(groups) if p])
    return dict(geo=out,versions=[np.__version__,scipy.__version__,pa.__version__],sources={f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in ['climate_2023.parquet','settlements_wup2025.parquet']})
if __name__=='__main__':
    print(json.dumps(read(Path(sys.argv[1])),allow_nan=False))
