# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Deterministic cuts of the original archives. Never add FAO parent totals to children."""
import csv, io, zipfile, hashlib, json, gzip, sys, subprocess
from pathlib import Path
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parents[3]
DIR=ROOT/'v6'
DATA=DIR/'inputs'
OLD=ROOT/'v5'
URLS={'wdi':'https://databank.worldbank.org/data/download/WDI_CSV.zip',
      'energy':'https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv',
      'fbs':'https://bulks-faostat.fao.org/production/FoodBalanceSheets_E_All_Data_(Normalized).zip',
      'trade':'https://bulks-faostat.fao.org/production/Trade_DetailedTradeMatrix_E_All_Data_(Normalized).zip'}
WDI="""SP.RUR.TOTL.ZS SP.POP.TOTL EG.CFT.ACCS.ZS EG.ELC.ACCS.ZS SH.H2O.SMDW.ZS SH.H2O.BASW.ZS SH.STA.SMSS.ZS SH.STA.BASS.ZS
EG.ELC.ACCS.RU.ZS EG.ELC.ACCS.UR.ZS EG.CFT.ACCS.RU.ZS EG.CFT.ACCS.UR.ZS SH.H2O.SMDW.RU.ZS SH.H2O.SMDW.UR.ZS
SH.H2O.BASW.RU.ZS SH.H2O.BASW.UR.ZS IT.NET.USER.ZS IT.CEL.SETS.P2 IT.NET.BBND.P2 SE.PRM.ENRR SE.SEC.ENRR SE.PRM.ENRL SE.SEC.ENRL
SH.MED.BEDS.ZS SH.MED.PHYS.ZS SH_UHC_SCI SH.XPD.OOPC.CH.ZS SH.STA.STNT.ZS SN.ITK.DEFC.ZS SN.ITK.MSFI.ZS EN.POP.SLUM.UR.ZS
SL.TLF.TOTL.IN SL.UEM.TOTL.ZS SL.EMP.TOTL.SP.ZS SL.ISV.IFRM.ZS SL.ISV.IFRM.FE.ZS SG.TIM.UWRK.FE SG.TIM.UWRK.MA
AG.LND.ARBL.HA AG.LND.AGRI.K2 ER.H2O.INTR.K3 ER.H2O.FWTL.K3 ER.H2O.FWST.ZS EG.USE.ELEC.KH.PC EG.ELC.LOSS.ZS
EN.ATM.PM25.MC.M3 EN.GHG.ALL.MT.CE.AR5 SP.DYN.LE00.IN SH.DYN.MORT NE.CON.PRVT.PC.CD NY.GDP.PCAP.CD IS.RRS.PASG.KM IS.RRS.GOOD.MT.K6""".split()
FOODS="2901 2905 2907 2909 2911 2912 2913 2914 2918 2919 2943 2949 2948 2960 2511 2807 2514 2734 2542 2555 2531 2546".split()
CODES={'511':'pop','664':'kcal','674':'protein','684':'fat','645':'kg','5142':'food','5611':'imports','5511':'prod','5911':'exports','5072':'stock','5301':'supply','5123':'loss','5521':'feed','5527':'seed','5131':'proc','5154':'other','5171':'visitors','5170':'residual'}
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def store(path,obj):
    payload=json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True).encode()
    if path.suffix=='.gz':payload=gzip.compress(payload,compresslevel=6,mtime=0)
    path.write_bytes(payload)
def rows(z):
    return io.TextIOWrapper(z.open(z.namelist()[0]),encoding='utf-8-sig',errors='replace',newline='')
def wdi(z):
    out=defaultdict(dict); meta={}
    for r in csv.DictReader(rows(z)):
        k=r['Indicator Code']
        if k not in WDI: continue
        meta[k]=r['Indicator Name']
        d={str(y):float(r[str(y)]) for y in range(2015,2025) if r.get(str(y))}
        if d:out[r['Country Code']][k]=d
    return dict(values=out,meta=meta,missing=sorted(set(WDI)-set(meta)))
def fbs(z):
    out=defaultdict(lambda:defaultdict(lambda:defaultdict(dict)))
    meta={}
    for r in csv.DictReader(rows(z)):
        yr=r['Year']; k=r['Item Code']; m=r['Area Code (M49)'].strip("'"); e=r['Element Code']
        if yr<'2019' or k not in FOODS+['2501'] or not r['Value'] or e not in CODES:continue
        if k not in ('2511','2807','2514','2501') and e not in ('664','674','684','645','5142'):continue
        meta[k]=r['Item']
        d=out[m][yr][k]
        assert CODES[e] not in d,(m,yr,k,e)
        d[CODES[e]]=float(r['Value'])
        d.setdefault('flags',{})[CODES[e]]=r['Flag']
    return dict(values=out,meta=meta)
def trade(z):
    # Commodity-specific reporter imports only. No mirror additions.
    out=[];meta={};flags=Counter()
    with z.open(z.namelist()[0]) as f:
        head=f.readline()
        assert b'Partner Country Code (M49)' in head and b'Year Code,Year,Unit,Value' in head
        stream=(line.decode('utf-8',errors='replace') for line in f if b'"5610"' in line and any(x in line for x in [b'"2023","2023"',b'"2022","2022"',b'"2021","2021"',b'"2024","2024"']))
        for r in csv.reader(stream):
            if len(r)!=16 or r[10]!='Import quantity' or r[13]!='t' or not r[14]:continue
            if any(s in r[8].lower() for s in ['wheat','maize','rice']):meta[r[6]]=r[8]
            if r[6] not in {'15','56','27','31','32','28','29','30'}:continue
            flags[r[15]]+=1
            out.append([r[4].strip("'"),r[1].strip("'"),r[6],r[12],float(r[14]),r[15]])
    assert out
    return dict(values=sorted(out),meta=meta,flags=dict(flags))
def energy(p):
    cols='electricity_generation electricity_demand net_elec_imports primary_energy_consumption hydro_electricity solar_electricity wind_electricity coal_electricity gas_electricity oil_electricity nuclear_electricity biofuel_electricity other_renewable_exc_biofuel_electricity carbon_intensity_elec'.split()
    result=defaultdict(dict)
    for r in csv.DictReader(p.open()):
        if r['year']>='2015' and len(r['iso_code'])==3:result[r['iso_code']][r['year']]={k:float(r[k]) for k in cols if r.get(k)}
    return dict(values=result,meta=cols)
def main(key):
    url=URLS[key]
    src=DATA/(key+('.csv' if key=='energy' else '.zip'))
    dest=DATA/(key+'.json.gz')
    if not src.exists():
        part=src.with_suffix('.part')
        subprocess.run(['curl','-fsSL','-C','-','--connect-timeout','25','--max-time','1800','-o',str(part),url],check=True)
        if key!='energy':zipfile.ZipFile(part).close()
        part.rename(src)
    if key=='energy':r=energy(src)
    else:
        with zipfile.ZipFile(src) as z:r={'wdi':wdi,'trade':trade,'fbs':fbs}[key](z)
    r.update(url=url,sha256=digest(src),size=src.stat().st_size)
    store(dest,r)
    print(key,len(r['values']),r['sha256'],r.get('missing'),r['meta'] if key in ('trade','fbs') else '',flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or URLS:main(k)
