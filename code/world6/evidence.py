# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Make small research-only, offline joins. All national tables keep their own units."""
import csv,gzip,json,math,statistics,collections
from extract import OLD,DIR,DATA,digest,store
from smelter import gas_outputs
def read(p):
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as f:return json.load(f)
def cut(k):return read(DATA/(k+'.json.gz'))
def rows(p):return csv.DictReader(p.open(encoding='utf-8-sig'))
def ilo(p):
    vals=collections.defaultdict(list)
    with gzip.open(p,'rt') as f:
        for r in csv.DictReader(f):
            if r['time']>'2023' or r['time']<'2015' or r['sex']!='SEX_T' or r['classif1']!='ECO_SECTOR_TOTAL' or r.get('classif2','CUR_TYPE_USD')!='CUR_TYPE_USD' or not r['obs_value']:continue
            vals[r['ref_area']].append([int(r['time']),float(r['obs_value']),r['source'],r['obs_status']])
    out={}
    for k,l in vals.items():
        last=max(i[0] for i in l)
        obs=sorted(i for i in l if i[0]==last)
        out[k]={'year':last,'value':statistics.median(i[1] for i in obs),'observations':obs}
    return out

def process_index(raw):
    fs=raw['factories'];output={}
    for key,r in fs.items():
        if r['route_status']!='ACTIVE' or not r['bands']['mid']:continue
        bands={}
        for name,b in r['bands'].items():
            bands[name]={s:b.get(k) for s,k in zip(['h','mj','power','carbon','capital','share','ref'],['labor_h','primary_MJ','electricity_kWh','policy_climate_kg_CO2e','capital_primary_MJ','coproduct_allocation_share','ref_qty'])}
            bands[name]['opMJ']=(b.get('operating') or {}).get('primary_MJ')
            bands[name]['opH']=(b.get('operating') or {}).get('labor_h')
        ins=[]
        for e in r['direct_required_inputs']:
            itm,c=e['item_id'],e['color_spec']
            f=e['supplier_factory_id'] or ''
            options=raw['items'].get(itm,{}).get(c,[])
            if not f and len(options)==1:f=options[0]
            if not f and itm=='DELIVERED_POTABLE_WATER' and e['unit']=='m³':f='DELIVERED_POTABLE_WATER'
            route=next((k for k in [f,f+'::'+itm+'::'+c] if k in fs and fs[k]['item_id']==itm and fs[k]['unit']==e['unit']),None)
            ins.append([itm,e['unit'],route,e['quantity_by_band']])
        output[key]=dict(factory=r['factory_id'],item=r['item_id'],unit=r['unit'],status=r['route_status'],bands=bands,inputs=ins,
            cuts=[[i['item_id'],i['unit'],i.get('cumulative_qty_mid')] for i in r.get('cutoff_inputs',[])] if 'cutoff_inputs' in r else None,upstream=r['bands']['mid'].get('top10_upstream'))
    return output

def build():
    sources={}
    def source(p):
        sources[str(p.relative_to(DIR.parent))]=digest(p)
        return p
    pop=OLD/'全球人口与生活气候图层-v1'
    demo=read(source(pop/'global_population_service_climate_v1.json'))
    geo=read(source(DATA/'spatial.json'))
    source(pop/'parquet_SHA256SUMS.txt')
    industry=OLD/'双版本发布包-v8.4/v8.4.78/v8.4.78/internal_research/cycle'
    proc=process_index(read(source(industry/'query_index_v84_78.json')))
    edgeFile=source(industry/'l2_edges_v84_78_with_capital.csv')
    source(industry/'l2_edges_v84_78.csv')  # Independent operating-only comparison in verify.py.
    # Keep gross outputs independent of allocation, and mark variants.
    products=collections.defaultdict(list)
    for e in rows(edgeFile):
        if e['matrix_role']=='B_PRODUCE':
            products[e['factory_id']].append([e['item_id'],e['unit'],e['value_mid'],e['operating_variant']])
    geoF=OLD/'工厂交通合一-v1'
    pins={r['pin_id']:r for r in rows(source(OLD/'全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv'))}
    od=list(rows(source(geoF/'factory_od_pin_level.csv')))
    prices=OLD/'全球国别成本与市场价底座-v1/raw_sources'
    macro=prices/'macro_labor/raw_downloads'
    wb=read(source(macro/'wb_countries.json'))[1]
    iso2={i['iso2Code']:i['id'] for i in wb}
    iso2.update(EL='GRC',UK='GBR',XK='XKX')
    elec=collections.defaultdict(dict)
    for r in rows(source(prices/'commodities_energy/country_energy_tariffs.csv')):
        if r['period'] in ['2023-S1','2023-S2','2024-S1','2024-S2'] and r['measure']=='residential_electricity' and 'I_TAX' in r['note'] and r['geography'] in iso2:
            elec[iso2[r['geography']]][r['period']]=float(r['value'])
    us={}
    for r in rows(source(prices/'market_benchmarks/observed_market_price_benchmarks.csv')):
        if r['source_id']=='BLS_AP':
            raw=read(source(prices/'market_benchmarks'/r['raw_file']))['Results']['series'][0]
            values=[float(m['value']) for m in raw['data'] if m['year']=='2023']
            assert raw['seriesID']==r['source_series'] and len(values)==12
            val=statistics.median(values)/(0.45359237 if r['unit']=='kg' else 1)
            assert math.isclose(val,float(r['price_mid_usd']),rel_tol=1e-6)
            us[r['item_id']]=dict(price=val,spec=r['notes'],series=r['source_series'],unit=r['unit'],prices=values)
    lab={k:ilo(source(p)) for k,p in dict(hours=macro/'ilo_HOW_TEMP_SEX_ECO_NB_A.csv.gz',wage=macro/'ilo_EAR_EHRA_SEX_ECO_CUR_NB_A.csv.gz',informal=DATA/'informal.csv.gz').items()}
    packages={}
    for k in ['energy','wdi','fbs','trade']:
        source(DATA/(k+'.json.gz'))
        packages[k]=cut(k)
    records={}
    iso_by_m={}
    byName={r['iso3']:r for r in demo['countries']}
    for r in demo['components']:
        k=r['iso3']
        assert k not in records
        m={'TWN':'158','XKX':'412'}.get(k,r['m49'])
        assert m not in iso_by_m
        iso_by_m[m]=k
        d={i:r.get(i) for i in ['iso3','name','m49','population','population_basis','status','hh_size','age_shares','households','services','floor_m2_household','source_raster_url','source_raster_sha256','parquet_sha256']}
        d['statCode']=m
        d['geo']=geo['geo'].get(k)
        if d['population']:
            assert d['geo'] and abs(sum(g['pop'] for g in d['geo']['groups'])-d['population'])<0.01,k
            assert sum(g['cells'] for g in d['geo']['groups'])==r['positive_pixels']
        d['lab']={key:v[k] for key,v in lab.items() if k in v}
        d['tariff']=elec.get(k)
        for key,ident in [('wdi',k),('energy',k),('fbs',m)]:
            d[key]=packages[key]['values'].get(ident,{})
        d['climate']={a:r.get('climate',{}).get(a) for a in ['hdd_annual','cdd_annual','hdd_peak_season','cdd_peak_season']}
        records[k]=d
    assert abs(sum(r['population'] or 0 for r in records.values())-sum(r['population'] or 0 for r in demo['countries']))<.01
    links=[];unmatched=collections.Counter()
    for i,j,c,y,v,flag in packages['trade']['values']:
        if c not in {'15','56','31'} or v<=0:continue
        if i in iso_by_m and j in iso_by_m and i!=j:links.append([iso_by_m[i],iso_by_m[j],c,y,v/1000,flag])
        else:unmatched[c,y]+=v
    meta={key:{a:b for a,b in pack.items() if a!='values'} for key,pack in packages.items()}
    meta['informal']='https://rplumber.ilo.org/data/indicator/?id=SDG_0831_SEX_ECO_RT_A&format=.csv.gz'
    meta['spatialVersions']=geo['versions'];meta['spatialSources']=geo['sources']
    gas=read(source(DATA/'gas.json.gz'))
    meta['EIA']=gas['source']
    meta['EIA_urls']=['https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2023.zip','https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2024.zip','https://www.eia.gov/electricity/data/eia860/archive/xls/eia8602023.zip']
    meta['income']=['https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ilc_di03?lang=en&time='+str(y)+'&unit=EUR' for y in (2023,2024)]
    source(DATA/'income.json');source(DATA/'income2024.json')
    pay=dict(tariffs=read(source(prices/'commodities_energy/raw_downloads/nrg_pc_204.json')),mapping={r['id']:r['iso2Code'] for r in wb})
    meta['files']=sources;meta['tradeUnmappedTonnes']={':'.join(k):v for k,v in unmatched.items()}
    store(DATA/'world.json.gz',dict(pay=pay,regions=records,links=links,process=proc,pins=pins,od=od,us=us,products=products,
                                    gasOutputs=gas_outputs(rows(edgeFile))))
    meta['worldSHA256']=digest(DATA/'world.json.gz')
    (DIR/'sources.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print('records, links, process, pins, OD, prices',len(records),len(links),len(proc),len(pins),len(od),len(us))
def load():return read(DATA/'world.json.gz')
if __name__=='__main__':build()
