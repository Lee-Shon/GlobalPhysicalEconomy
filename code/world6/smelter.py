# [AI-GENERATED / AI-ASSISTED RESEARCH CODE — MAY CONTAIN ERRORS OR HALLUCINATIONS]
# License: MITNC-1.0 (Open to all except Anthropic, PBC). See LICENSE & AI_DISCLOSURE.md.
"""Bound a possible SO2 transfer inside a query. No credit for unverified disposal."""
from math import fsum, isfinite

GAS = 'SO2_SMELTER_GAS'
ACID = 'SMELTER_GAS_ACID'
METALS = {'ZINC_REFINERY', 'COPPER_SMELTER', 'LEAD_SMELTER'}


def amount(value):
    n = float(value)
    if not isfinite(n) or n < 0:
        raise ValueError(('SO₂ 数量无效', value))
    return n


def gas_outputs(edges):
    """Require reciprocal eligibility. Mid stays in the existing gross product table."""
    rates = {}
    receivers = []
    for r in edges:
        if r['item_id'] != GAS:
            continue
        k = r['factory_id']
        if r['unit'] != 'kg' or r['ref_unit'] != 'kg' or r['operating_variant']:
            raise ValueError(('冶炼气单位或工艺分支改变', k))
        if r['matrix_role'] == 'B_PRODUCE':
            if (k in rates or r['waste_receiver_factory_id'] != ACID
                    or r['waste_disposition_status'] != 'PAIRED_RECEIVER_TRANSFER'):
                raise ValueError(('冶炼气产出重复或接收方不符', k))
            rates[k] = {b: amount(r['value_'+b]) for b in ('narrow', 'wide')}
        elif r['matrix_role'] == 'A_CONSUME' and k == ACID:
            receivers.append(set(r['waste_eligible_source_factory_ids'].split('|')))
        else:
            raise ValueError(('冶炼气工艺需重新核对', k))
    if set(rates) != METALS or receivers != [METALS]:
        raise ValueError('冶炼气供受双方名单不符')
    return rates


def match(sources, acid_kg, per_kg):
    """One shared sink. Components are potential supplies, never separate claims."""
    produced = amount(fsum(amount(v) for v in sources.values()))
    required = amount(amount(acid_kg) * amount(per_kg))
    if not per_kg:
        raise ValueError('制酸耗气系数缺失或为零')
    matched = min(produced, required)
    return dict(sourcesKg=sources, producedKg=produced, requiredKg=required,
                maxMatchedKg=matched, minUnplacedKg=produced-matched,
                minShortKg=required-matched, requestedAcidKg=acid_kg,
                maxSupportedAcidKg=min(acid_kg, matched/per_kg), confirmedTransferKg=None)


class Smelter:
    def __init__(self, db, band, raw, parts):
        self.rates = {}
        self.parts = parts
        for k in METALS | {ACID}:
            proc = db['process'][k]
            b = proc['bands'][band]
            if (proc['factory'], proc['unit'], b['ref'], b['share']) != (k, 'kg', 1, 1):
                raise ValueError(('冶炼气需重新核对批量和联产份额', k))
            if k in METALS:
                row, = [r for r in db['products'][k] if r[0] == GAS]
                if row[1] != 'kg' or row[3]:
                    raise ValueError(('冶炼气产物口径改变', k))
                self.rates[k] = amount(row[2] if band == 'mid' else db['gasOutputs'][k][band])
        inlet, = [(k, u, a) for k, rows in raw.items() for i, u, a in rows if i == GAS]
        if inlet[:2] != (ACID, 'kg') or any(i == GAS for rows in parts.values() for _, i, _, _ in rows):
            raise ValueError('制酸耗气已改供方，需重新核对是否重复计入')
        self.per_kg = amount(inlet[2])
        if not self.per_kg:
            raise ValueError('制酸耗气系数为零')

    def trace(self, key, qty, activities):
        volumes = {k: v for k, v, _ in activities if k in self.rates or k == ACID}
        if not volumes:
            return None
        pool = {k: volumes[k]*self.rates[k] for k in sorted(volumes) if k in self.rates}
        direct = None
        if key in self.rates:
            purchased = fsum(a*qty for k, i, u, a in self.parts[key]
                             if (k, i, u) == (ACID, 'ACID_H2SO4', 'kg'))
            direct = match({key: qty*self.rates[key]}, purchased, self.per_kg)
        return dict(item=GAS, receiver=ACID, basis='recipe_upper_bound',
                    kgPerKgAcid=self.per_kg, direct=direct,
                    chain=match(pool, volumes.get(ACID, 0), self.per_kg))
