# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Clean and slim down legacy 1,721 factory pins per G001 rules.

Outputs under v6/factory_pins_clean/ (never mutating frozen v5 originals):
- upstream_sample_pins_2023.csv: Verified 2023-operating exact-site upstream samples only
- downstream_city_cluster_allocation.csv: City-cluster rough estimate from 2023 stats + POPULATION_MASTER
- rejected_upstream_anchors_and_approx.csv: Stripped national/region anchors, non-exact, post-2023 & merged sites
- retired_downstream_pins.csv: Retired downstream manual pins
- pin_cleanup_summary.json: Full before/after audit numbers
"""
import csv, gzip, json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V5_PINS = ROOT / 'v5/全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv'
V5_CLS = ROOT / 'v5/全球抽象工厂钉图-v1/factory_placement_classification.csv'
WORLD_GZ = ROOT / 'v6/inputs/world.json.gz'
SPATIAL_JSON = ROOT / 'v6/inputs/spatial.json'
OUT = ROOT / 'v6/factory_pins_clean'

UPSTREAM_FAMILIES = {'矿产采选', '金属冶炼与加工', '油气煤及炼制', '资源及场址'}
PRIMARY_AG_FIDS = {
    'FIELD_GRAINS_RAINFED', 'OILSEED_FARM', 'CANE_FARM', 'PADDY_RICE_IRRIGATED',
    'TIMBER_HARVEST', 'DAIRY_FARM', 'PEANUT_FARM', 'TOBACCO_FARM',
    'BEVERAGE_CROPS', 'TEA_COFFEE_COCOA', 'PULPWOOD_V42',
}
EXACT_PRECS = {
    'EXACT_SITE', 'SITE', 'COMPLEX', 'PARK', 'FIELD', 'GATE',
    'reported_site', 'facility_source', 'complex_source', 'INDUSTRIAL_PARK',
}

# Explicit 2023-operating / non-merged audit exclusions among exact-coord upstream pins
EXCLUDED_UPSTREAM_PINS = {
    'V2_0451': 'POST_2023_COMMISSIONING (Dangote Lekki Refinery commercial ops 2024)',
    'V2_0557': 'MULTI_PLANT_MERGED_SITE (Paraguaná merges Amuay + Cardón refineries)',
    'V2_0264': 'SHARED_DUPLICATE_ANCHOR (Zhoushan FCC shares exact anchor with V2_0265)',
    'V2_0360': 'SHARED_DUPLICATE_ANCHOR (Jamnagar FCC shares exact anchor with V2_0359)',
    'V2_0176': 'POST_2023_COMMISSIONING (Midong 3.5 GW Solar Park grid-connected Jun 2024)',
    'V2_0430': 'POST_2023_COMMISSIONING (Tizert Mine operating since 2025)',
    'V2_0333': 'MULTI_PLANT_MERGED_SITE (PTBA Tanjung Enim multi-mine GEM aggregate)',
}


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in fieldnames})


def coord_key(r):
    try:
        return (round(float(r['latitude']), 4), round(float(r['longitude']), 4))
    except (ValueError, TypeError):
        return None


def main():
    with V5_PINS.open(encoding='utf-8-sig', newline='') as f:
        pins = list(csv.DictReader(f))
    with V5_CLS.open(encoding='utf-8-sig', newline='') as f:
        cls = {r['factory_id']: r for r in csv.DictReader(f)}

    # Count original coordinate collisions
    orig_coords = Counter(coord_key(r) for r in pins if coord_key(r))
    orig_dup_coords = sum(1 for v in orig_coords.values() if v > 1)
    orig_dup_pins = sum(v for v in orig_coords.values() if v > 1)

    retired_downstream = []
    rejected_upstream = []
    kept_upstream = []

    for r in pins:
        fam = cls.get(r['factory_id'], {}).get('factory_family') or r['factory_family']
        is_national_anchor = (
            r['coord_precision'] == 'region_anchor'
            or 'national output' in r['annual_capacity_value'].lower()
            or '全国' in r['annual_capacity_value']
        )
        is_upstream = (fam in UPSTREAM_FAMILIES) or (r['factory_id'] in PRIMARY_AG_FIDS) or is_national_anchor

        if not is_upstream:
            retired_downstream.append({
                **r,
                'canonical_family': fam,
                'disqualified_reason': 'DOWNSTREAM_GENERAL_MANUFACTURING_RETIRED',
            })
            continue

        # Iron Law 1: Never stuff national output or regional anchor into a single town pin
        if is_national_anchor:
            rejected_upstream.append({
                **r,
                'canonical_family': fam,
                'disqualified_reason': 'NATIONAL_OR_REGION_ANCHOR',
            })
            continue

        # Explicit post-2023 / multi-plant merge / shared duplicate exclusions
        if r['pin_id'] in EXCLUDED_UPSTREAM_PINS:
            rejected_upstream.append({
                **r,
                'canonical_family': fam,
                'disqualified_reason': EXCLUDED_UPSTREAM_PINS[r['pin_id']],
            })
            continue

        # Exclude HISTORICAL / PROJECT tier_class
        if r['tier_class'] in ('HISTORICAL', 'PROJECT'):
            rejected_upstream.append({
                **r,
                'canonical_family': fam,
                'disqualified_reason': f"NON_2023_OPERATING_TIER ({r['tier_class']})",
            })
            continue

        # Iron Law 2: Keep only exact-site coordinates for upstream samples
        if r['coord_precision'] not in EXACT_PRECS:
            rejected_upstream.append({
                **r,
                'canonical_family': fam,
                'disqualified_reason': f"NON_EXACT_COORDINATE ({r['coord_precision']})",
            })
            continue

        kept_upstream.append({
            **r,
            'canonical_family': fam,
            'pin_role': 'PROCESS_AND_DISTANCE_SAMPLE_ONLY',
            'total_supply_authority': 'NATIONAL_ENERGY_INDUSTRIAL_STATS_2023',
        })

    # Deduplicate any remaining exact coordinate collisions in kept_upstream (e.g. Grasberg Cu + Au)
    seen_coords = {}
    deduped_upstream = []
    for r in kept_upstream:
        ck = coord_key(r)
        if ck and ck in seen_coords:
            rejected_upstream.append({
                **{k: r[k] for k in pins[0].keys()},
                'canonical_family': r['canonical_family'],
                'disqualified_reason': f"EXACT_COORD_COLLISION_WITH_{seen_coords[ck]}",
            })
            continue
        if ck:
            seen_coords[ck] = r['pin_id']
        deduped_upstream.append(r)

    # Build downstream city-cluster rough allocation from 2023 stats + POPULATION_MASTER hubs
    with gzip.open(WORLD_GZ, 'rt') as f:
        world = json.load(f)
    with SPATIAL_JSON.open() as f:
        spatial = json.load(f)['geo']

    # Weight each country by 2023 electricity_demand (TWh); fallback to 2023 labor force if missing
    elec_raw = {}
    labor_raw = {}
    for iso, r in world['regions'].items():
        if not r.get('population'):
            continue
        ed = r.get('energy', {}).get('2023', {}).get('electricity_demand')
        lf = r.get('wdi', {}).get('SL.TLF.TOTL.IN', {}).get('2023')
        if ed and ed > 0:
            elec_raw[iso] = float(ed)
        if lf and lf > 0:
            labor_raw[iso] = float(lf)

    total_elec = sum(elec_raw.values())
    # Estimate electricity-equivalent weight for countries with labor force but no electricity_demand
    elec_per_worker = total_elec / sum(labor_raw[i] for i in elec_raw if i in labor_raw)
    country_weight = {}
    country_basis = {}
    for iso, r in world['regions'].items():
        if not r.get('population'):
            continue
        if iso in elec_raw:
            country_weight[iso] = elec_raw[iso]
            country_basis[iso] = 'OWID_EIA_2023_ELECTRICITY_DEMAND_TWH'
        elif iso in labor_raw:
            country_weight[iso] = labor_raw[iso] * elec_per_worker * 0.25  # conservative low-electrification fallback
            country_basis[iso] = 'WDI_2023_LABOR_FORCE_FALLBACK'

    total_weight = sum(country_weight.values())
    city_rows = []
    for iso, w in sorted(country_weight.items(), key=lambda x: -x[1]):
        c_share = w / total_weight
        geo = spatial.get(iso, {})
        hubs = geo.get('hubs') or []
        if hubs:
            hub_pop_sum = sum(max(1.0, float(h.get('wup_population_2025_nonadditive') or 0)) for h in hubs)
            for rank, h in enumerate(hubs, 1):
                h_pop = max(1.0, float(h.get('wup_population_2025_nonadditive') or 0))
                h_share_in_country = h_pop / hub_pop_sum
                city_rows.append({
                    'country_iso3': iso,
                    'country_name': world['regions'][iso]['name'],
                    'hub_rank': rank,
                    'city_cluster_name': h['name'],
                    'latitude': round(float(h['lat']), 5),
                    'longitude': round(float(h['lon']), 5),
                    'hub_pop_wup2025': round(h_pop),
                    'country_stat_basis': country_basis[iso],
                    'country_global_share_pct': round(c_share * 100, 6),
                    'hub_country_share_pct': round(h_share_in_country * 100, 4),
                    'hub_global_share_pct': round(c_share * h_share_in_country * 100, 6),
                    'allocation_precision': 'CITY_CLUSTER_ROUGH_ESTIMATE',
                })
        elif geo.get('center'):
            lon, lat = geo['center']
            city_rows.append({
                'country_iso3': iso,
                'country_name': world['regions'][iso]['name'],
                'hub_rank': 1,
                'city_cluster_name': f"{world['regions'][iso]['name']} (country center)",
                'latitude': round(float(lat), 5),
                'longitude': round(float(lon), 5),
                'hub_pop_wup2025': round(world['regions'][iso]['population']),
                'country_stat_basis': country_basis[iso],
                'country_global_share_pct': round(c_share * 100, 6),
                'hub_country_share_pct': 100.0,
                'hub_global_share_pct': round(c_share * 100, 6),
                'allocation_precision': 'COUNTRY_CENTER_ROUGH_ESTIMATE',
            })

    base_cols = list(pins[0].keys())
    write_csv(
        OUT / 'upstream_sample_pins_2023.csv',
        deduped_upstream,
        base_cols + ['canonical_family', 'pin_role', 'total_supply_authority'],
    )
    write_csv(
        OUT / 'retired_downstream_pins.csv',
        retired_downstream,
        base_cols + ['canonical_family', 'disqualified_reason'],
    )
    write_csv(
        OUT / 'rejected_upstream_anchors_and_approx.csv',
        rejected_upstream,
        base_cols + ['canonical_family', 'disqualified_reason'],
    )
    write_csv(
        OUT / 'downstream_city_cluster_allocation.csv',
        city_rows,
        [
            'country_iso3', 'country_name', 'hub_rank', 'city_cluster_name',
            'latitude', 'longitude', 'hub_pop_wup2025', 'country_stat_basis',
            'country_global_share_pct', 'hub_country_share_pct',
            'hub_global_share_pct', 'allocation_precision',
        ],
    )

    kept_coords = Counter(coord_key(r) for r in deduped_upstream if coord_key(r))
    kept_dup_coords = sum(1 for v in kept_coords.values() if v > 1)

    summary = {
        'before': {
            'total_pins': len(pins),
            'distinct_factory_ids': len({r['factory_id'] for r in pins}),
            'duplicate_coord_pairs': orig_dup_coords,
            'pins_sharing_exact_coord': orig_dup_pins,
            'steel_pins': sum(1 for r in pins if r['factory_id'] in ('STEEL_INTEGRATED', 'STEEL_EAF')),
            'refinery_pins': sum(1 for r in pins if r['factory_id'] in ('REFINERY', 'REFINERY_FCC_GASOLINE', 'REFINERY_FUEL_OIL')),
            'major_power_pins': sum(1 for r in pins if r['factory_id'] in ('HYDRO_POWER', 'COAL_POWER', 'NUCLEAR_POWER', 'GAS_POWER', 'SOLAR_POWER', 'WIND_POWER')),
            'national_region_anchor_pins': sum(1 for r in pins if r['coord_precision'] == 'region_anchor' or 'national output' in r['annual_capacity_value'].lower()),
        },
        'after': {
            'upstream_sample_pins_2023': len(deduped_upstream),
            'upstream_distinct_factory_ids': len({r['factory_id'] for r in deduped_upstream}),
            'upstream_duplicate_coord_pairs': kept_dup_coords,
            'steel_sample_pins': sum(1 for r in deduped_upstream if r['factory_id'] in ('STEEL_INTEGRATED', 'STEEL_EAF')),
            'refinery_sample_pins': sum(1 for r in deduped_upstream if r['factory_id'] in ('REFINERY', 'REFINERY_FCC_GASOLINE', 'REFINERY_FUEL_OIL')),
            'major_power_sample_pins': sum(1 for r in deduped_upstream if r['factory_id'] in ('HYDRO_POWER', 'COAL_POWER', 'NUCLEAR_POWER', 'GAS_POWER', 'SOLAR_POWER', 'WIND_POWER')),
            'retired_downstream_pins': len(retired_downstream),
            'retired_downstream_factory_ids': len({r['factory_id'] for r in retired_downstream}),
            'rejected_upstream_total': len(rejected_upstream),
            'rejected_upstream_by_reason': dict(Counter(r['disqualified_reason'].split(' (')[0] for r in rejected_upstream)),
            'downstream_city_clusters': len(city_rows),
            'downstream_countries_covered': len({r['country_iso3'] for r in city_rows}),
            'downstream_global_share_sum_pct': round(sum(r['hub_global_share_pct'] for r in city_rows), 4),
        },
        'top_kept_upstream_factories': dict(Counter(r['factory_id'] for r in deduped_upstream).most_common(15)),
        'top_downstream_countries_pct': [
            {'iso3': iso, 'name': world['regions'][iso]['name'], 'share_pct': round(w / total_weight * 100, 2)}
            for iso, w in sorted(country_weight.items(), key=lambda x: -x[1])[:10]
        ],
    }
    (OUT / 'pin_cleanup_summary.json').write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + '\n', encoding='utf-8'
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
