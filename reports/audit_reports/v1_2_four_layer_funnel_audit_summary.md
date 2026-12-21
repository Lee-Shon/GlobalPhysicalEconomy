# GlobalPhysicalEconomy `v1.2` — Four-Layer Review Funnel & External Codex Audit Summary

> **Final Verdict**: **GO** (Gate 1 Hard Assertions **8/8 PASS** · Gate 2 Fixed 30-Point Stress Card **0 accounting mismatches**, max error `0.076 MJ/t` · Gate 3 External Mac `codex` (`gpt-6.2-sol / medium`) **GO**).

## 1. Why `v1.2` Was Built (4-Layer Review Funnel Uncovered 5 Systemic Bugs)

After releasing `v1.1`, we introduced a permanent **4-Layer Review Funnel**:
1. **Gate 1 (Hard Graph Assertions)**: Automated full-graph invariants on all 342M nodes / 799M edges.
2. **Gate 2 (Fixed 30-Point Stress Card)**: 5 Developed + 5 Developing + 10 Remote/Extreme + 5 Edge-Sea/Icebreaker Sentinels + **5 True Off-Network Wilderness Points (`access_km > 15 km`)**, with exact edge-by-edge mode replay (`static_modes`).
3. **Gate 3 (Independent External Codex Audit)**: Read-only review by external `codex` (`gpt-6.2-sol / medium`).
4. **Gate 4 (Human Visual & Domain Sign-off)**: Publication-grade Equal Earth `log2` static + 4-season inspection.

This funnel immediately exposed **5 systemic P0 issues** plus **4 P1 physical refinements**, all of which are now resolved in `v1.2`:

| ID | Systemic Issue Uncovered | `v1.2` Structural Fix | Verified Result |
|---|---|---|---|
| **P0-1** | **1,192,143 shared road+rail level-crossing nodes** allowed free `0 MJ/t` road↔rail teleportation | Physically split all 1,192,143 directed & undirected shared nodes into `(u_road, u_rail)` in `global_v12_csr`; kept `10 MJ/t` `road_rail` links only within 3.5 km of verified public freight yards | `shared_road_rail_nodes = 0` (`ASSERT_zero_shared_road_rail_nodes = true`) |
| **P0-2** | **Post-hoc Amazon relaxation** broke `pred_node_idx` / `pred_edge_idx` path accounting | Removed post-hoc patching; embedded 10 native directed Amazon mainstem `inland_water` edges (`Vila do Conde ↔ Porto Santana ↔ Santarem ↔ Itacoatiara ↔ Manaus ↔ Iquitos`, 3,700 km) directly into CSR and restored Atlantic mouth gateway `Vila do Conde` (`dist_to_ocean = 1.21 km`) | `max_path_accounting_err = 0.076 MJ/t` across all 30 points; Manaus `207.6 MJ/t`, Iquitos `512.3 MJ/t` |
| **P0-3** | **Off-network wilderness (`access_km > 15 km`)** inherited national `P2` paved rates (e.g., Tibet Changtang priced at `1.15 MJ/t·km`) | Forced `P4` (`2.604312 × 1.3 = 3.39 MJ/t·km`) globally whenever `access_km > 15 km` (and applied `P4` monsoon multipliers seasonally) | Deep Amazon (`208.7 km`), Sahara Tenere (`50.5 km`), Tibet Changtang (`90.4 km`) all exact `3.39 MJ/t·km` |
| **P0-4** | **Winter high-altitude mountain passes (`>4,500 m`)** lacked snow closure / traction physics | Closed unpaved (`P3/P4`) mountain roads at `elev > 4,500 m & Tavg < -5°C` in winter (`DJF` NH / `JJA` SH); kept paved highways (`P1/P2`) open with `1.35×` snow-chain penalty and railways open year-round | Lhasa stays open in `DJF` via Qinghai-Tibet Railway (`1,324.0 -> 1,374.5 MJ/t`); unpaved 5,000 m Changtang wilderness snow-closed in `DJF` |
| **P0-5** | **Dedicated private iron-ore railways & mine loadout loops** (e.g., BHP 427 km Newman–Port Hedland rail) routed general cargo | Filtered 48 private/industrial/mining yards from `osm-freight-yards.parquet` globally and removed isolated closed-loop private ore railways (Pilbara WA, Liberia iron-ore, Guinea bauxite) from the general-cargo network | `private_dedicated_ore_rail_edges = 0`; Gibson Desert now routes `1,084.8 km` public road (`1,797.9 MJ/t`) |
| **P1-1..4** | **Urban core `SMOD=30` monsoon spikes, closed Sino-Indian LAC border, Arctic Arc7 ice-class shipping, Lena breakup, meandering river sampling** | Upgraded `GHS-SMOD=30` untagged urban roads from `P4 -> P2` (38.8M edges); closed 252 `CHN↔IND` direct LAC road edges; enabled Western NSR Arc7 ice-class shipping (`2.2×` fuel in `DJF/MAM`); added Lena River `MAM/SON` breakup staging; applied 3×3 max filter to `HydroRIVERS` | Mumbai `JJA` jump `+35% -> +1.5%`; Norilsk `DJF` `2,149 -> 710.3 MJ/t`; Yakutsk `MAM/SON` breakup `+18.1 MJ/t`; Duluth uses `1,338 km` Mississippi/Great Lakes water |

## 2. Final `v1.2` Headline Benchmarks (Area-Weighted, Ice-Free `lat >= -60°`)

- **Global Static**: Ice-free median **`665.6 MJ/t`** | Direct `≤25 km` **`522.4 MJ/t`** | Direct `≤5 km` **`408.8 MJ/t`**
- **Four Seasons**:
  - **`DJF`**: `686.3 MJ/t` (unreachable `5.06%`, `40` frozen ports, `66,116 km` frozen rivers, `32,591` high-pass unpaved road edges closed)
  - **`MAM`**: `685.6 MJ/t` (unreachable `4.46%`, `13` frozen ports, `2.25M km` spring-thaw `P4` roads)
  - **`JJA`**: `681.0 MJ/t` (unreachable `1.96%`, `0` frozen ports, `4.52M km` monsoon `P4` roads)
  - **`SON`**: `665.0 MJ/t` (unreachable `4.33%`, `10` frozen ports, `3.02M km` wet `P4` roads)
- **5-Region Static Comparison**:
  - West/Central Europe: **`141.2 MJ/t`** (`0.441 MJ/t·km`)
  - Central China: **`235.8 MJ/t`** (`0.367 MJ/t·km`)
  - North America Great Lakes: **`385.1 MJ/t`** (`0.392 MJ/t·km`)
  - India Core: **`427.7 MJ/t`** (`0.695 MJ/t·km`, `JJA` monsoon `440.7`)
  - Amazon Basin: **`1,087.6 MJ/t`** (`0.756 MJ/t·km`, `MAM` wet season `1,901.3`)

## 3. Known Scope Boundaries (P2)
- Measures **physical transport energy potential** on mapped infrastructure — excludes active war blockades (e.g., Odesa), geopolitical tariffs/visas, commercial spot rates, and sub-seasonal weekly ice-free windows (e.g., Churchill late July–early November).
- Wilderness `P4` access energy represents a physical lower-bound cost for off-network terrain rather than certified heavy-truck drivability.
