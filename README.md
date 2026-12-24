# GlobalPhysicalEconomy

**Global Physical Economy Model · 全球物理经济模型（Public Research Preview · v1.9）**

> **Overview (English):** An open, AI-assisted exploratory research model built strictly in **physical units** (mass, energy `MJ`, labor hours `h`, and spatial freight energy `MJ/tonne`) rather than monetary valuation. It combines a 747-process physical input-output library, a 2023 global macro living-budget model, and a **342M-node / 800M-edge global multimodal transport network** (roads, railways, Top-25 navigable rivers, 1,466 deep-water ocean ports, and 4-season freeze/monsoon dynamics) solving delivered freight energy to the nearest deep-water ocean port. All audit logs and known limitations are published transparently ([`AI_DISCLOSURE.md`](AI_DISCLOSURE.md), [`reports/audit_reports/`](reports/audit_reports/)). **Independent critique, anomaly reports, and methodological corrections via Issues/PRs are warmly welcomed.**

本项目构建了一个基于**物理量纲**（质量、能源、劳动工时与空间运输能耗）而非货币估值的全球宏观经济模型，用于量化三个核心问题：
1. 在现有工程技术、自然地理与工业产能约束下，全球 80.9 亿人口的**实物生产边界**与体面生活供给能力；
2. 维持基本与现代生活标准的**全链最低必要工时与能耗下限**；
3. 物理可行下限与现实经济表现之间的差距——量化能源转换损耗、空间物流阻力与市场组织摩擦的相对占比。

> 本仓库为**人机协作与 AI 辅助生成的探索性研究预览版**，而非官方统计公报。模型边界、已知误差与全部内部审计报告均原样公开，详见 [`AI_DISCLOSURE.md`](AI_DISCLOSURE.md) 与 [`reports/audit_reports/`](reports/audit_reports/)。非常欢迎研究者与同行通过 Issue / PR 指出任何地理、工程或口径上的异常与偏差。

---

## 一、模型原理（Model Architecture）

模型由四个相互衔接的物理核算层构成，避免传统货币口径中价格波动、汇率扭曲与金融计价带来的遮蔽：

### 1. 实物投入产出矩阵（Physical Input-Output）
- **核心方程**：在实物单位上建立工艺技术系数矩阵 $A$（行与列对应抽象生产功能与中间品），对任意终端需求向量 $y$，通过稀疏线性系统求解全链总产出 $x$：
  $$(I - A)x = y$$
- **实现模块**：[`code/world6/chain.py`](code/world6/chain.py) 基于 `scipy.sparse.linalg.splu` 递归展开上游供应链，将终端产品或年度生活消费篮子映射为全链**直接/间接工时（`h`）、一次能源（`MJ`）、电力（`kWh`）、碳排放与资本设备折旧**。
- **不确定性表达**：所有工艺系数均保留 `narrow / mid / wide` 三档工程区间，用于敏感性分析而非单点断言。

### 2. 空间运输能耗势能场（Spatial Transport Cost Potential）
- **核心思想**：真实经济并非无摩擦的“单点经济”，矿产、粮食与工业品的生产受制于地形、路网密度、海运港口可达性与季节气候。
- **建模方法**：基于全球开放路网、铁路、内河与海运拓扑，统一赋予各运输方式的单位质量-距离物理能耗权重（`MJ/(t·km)`，综合坡度、路面等级、公铁场站换装阻力及四季气象影响），通过全图最短路求解全球陆地网格至最近深水港的**最小送达能耗势能场（`MJ/t`）**。
- **物理边界**：刻画的是基础设施物理能耗下限，不含商业运价波动、关税壁垒、战区封锁或运力拥堵上限。

### 3. 宏观生活底账与粮食空间调配（Macro Living Budget & Dispatch）
- **生活状态边界**：[`code/world6/living.py`](code/world6/living.py) 以 2023 年为基准，对各国人口的供电、清洁炊事、安全饮水、膳食热量及工时进行统计汇总，并在缺乏联合微调查数据时使用边际重叠界（Fréchet 界）给出多维达标率的严格上下界。
- **空间供需平衡**：[`code/world6/dispatch.py`](code/world6/dispatch.py) 基于各国粮食产量与贸易数据求解区域供需调配（数据缺失国家显式标记 `missingSources`，不静默视为达标）。

### 4. 实物与货币/制度对照层（Physical-to-Market Bridge）
- [`code/world6/money.py`](code/world6/money.py)、[`code/world6/future.py`](code/world6/future.py)、[`code/world6/plants.py`](code/world6/plants.py) 与 [`code/world6/road.py`](code/world6/road.py) 将物理成本与各国收入分布、零售价格、非正规就业、电厂调度及基建修路边际回报对照，用于拆解“工程物理成本”与“现实市场价格/工时”之间的组织摩擦。

---

## 二、数据收集与底账构建（Data Collection & Sources）

本仓库数据按四条主线收集、清洗并统一到 2023 基准口径（上游数据源完整署名与许可协议见 [`NOTICE.md`](NOTICE.md)）：

| 数据层 | 仓库路径 / 发布位置 | 原始公开数据源 | 口径与清洗说明 |
|---|---|---|---|
| **宏观人口与生活指标** | `data/world6_inputs/wdi.json.gz`<br>`income.json` / `income2024.json`<br>`informal.csv.gz` | World Bank WDI、ILOSTAT、Eurostat、BLS | 统一按 ISO3 国家/地区代码对齐至 2023 基准（缺 2023 年则取最近历史年并记录年份），涵盖人口、就业、工时、非正规就业、水电接入率与收入分布。 |
| **粮食与农产品贸易** | `data/world6_inputs/fbs.json.gz`<br>`trade.json.gz` | FAOSTAT（Food Balance Sheets & Detailed Trade Matrix） | 提取 2023 膳食热值、主粮产量与双边贸易量，供区域供需平衡与调配求解使用。 |
| **能源与电力底账** | `data/world6_inputs/energy.json.gz`<br>`gas.json.gz` | OWID Energy、U.S. EIA（Form 860 / 923） | 汇总全球一次能源与发电结构，并保留美国燃气机组级参数用于电力调度子模块实验。 |
| **人口空间与气候格网** | `data/world6_inputs/spatial.json` | 243 国人口格网、UN WUP 2025 聚落、2023 气候度日 | 由 [`code/world6/spatial.py`](code/world6/spatial.py) 聚合生成各地区城乡聚落距离与采暖/制冷度日（HDD/CDD）。 |
| **抽象工业工艺库** | `data/process_library/l2_edges_v84_78*.csv`<br>`query_index_v84_78.json.gz` | USLCI、U.S. EPA USEEIO 及公开工程物料/能量配平 | 涵盖 **747 种抽象生产功能、871 条产品工艺链**（含资本折旧扩展版）；每条边标注证据等级（`evidence_tier`）、`narrow/mid/wide` 区间与来源参考。 |
| **全球多式联运势能栅格** | [Releases `v1.9`](https://github.com/Lee-Shon/GlobalPhysicalEconomy/releases/tag/v1.9)<br>（`global_v19_potential_mid.npz` 及四季包） | Overture Maps、OpenStreetMap、NGA WPI、USACE、HydroRIVERS、WorldClim v2.1、GHS-SMOD | 基于统一物理规则重建全球多式联运有向图，输出静态及 `DJF / MAM / JJA / SON` 四季深水港送达能耗栅格（遵守 ODbL 1.0 / CDLA-Permissive-2.0 / CC-BY-4.0）。 |

### 数据清洗原则与已知边界
1. **剥离高错率工厂点位**：早期尝试为 1,721 座具名工厂人工/AI 落钉，抽样审计确认错误率达 37.5%（存在大量城市中心点冒充厂址与全国产量堆单点问题），本公开版已将其**彻底剥离**，仅保留抽象工艺库（详见 [`reports/audit_reports/factory_pins_audit_27.md`](reports/audit_reports/factory_pins_audit_27.md)）。
2. **局部物料未闭环与推算属性**：部分副产物（如炼锌二氧化硫烟气）与上游小宗辅料仍采用工程中位估算；全球交通图中部分道路等级按城乡密度与地形规则推断（`inferred`）。
3. **模块耦合边界**：`world6` 各子模块当前为分层独立可运行架构，尚未实现全模块自动闭环联动（例如电厂停机尚不会自动反馈至居民生活清单）。

---

## 三、全球深水港送达能耗基准（`v1.9`）

下图基于 `v1.9` 全球多式联运势能栅格绘制（在 `v1.8` 全球铁路断轨缝合与 Top-25 通航大河全线贯通基础上，进一步补全 26 座老版 NGA WPI 漏录的近 20 年新建超级深水大港——含杜库姆、拉穆、克里比、丹吉尔地中海、钱凯、莱基、汉班托塔、珠海高栏、洋山、曹妃甸、锡尼什等，封顶 `P2` 铺装公路 19,099 条 `>15%` DEM 假陡坡尖刺并打通智利奇洛埃岛滚装渡轮，9/9 Gate 1 硬断言全通过、15/15 现代新港与 12/12 主要大岛全通过；完整报告见 [`reports/audit_reports/v1_9_modern_ports_and_dem_cap_audit.md`](reports/audit_reports/v1_9_modern_ports_and_dem_cap_audit.md)）：
- **全球无冰陆地面积加权中位值**：`559.3 MJ/t`（路网 `≤25 km` 直达区域 `445.9 MJ/t`，有效覆盖 **`99.50%`**）；
- **典型区域基准**：西欧 `129.5 MJ/t`｜中国中部 `200.3 MJ/t`｜北美五大湖 `320.4 MJ/t`｜印度核心 `390.9 MJ/t`｜亚马逊盆地 `847.6 MJ/t`；
- **四季无冰中位值**：`DJF 601.1` / `MAM 595.4` / `JJA 572.1` / `SON 579.3 MJ/t`。

![Global Delivered Freight Energy v1.9](figures/global_transport_energy_scientific_v1_9.png)

![Global Delivered Freight Energy Four Seasons v1.9](figures/global_transport_energy_four_seasons_v1_9.png)

---

## 四、仓库结构与复现

```text
├── code/world6/             # 本地离线交互式物理经济模型（Python + 静态前端）
├── data/
│   ├── process_library/     # 747 抽象生产功能与 871 条产品工艺链（CSV / JSON.GZ）
│   └── world6_inputs/       # 2023 全球宏观人口、能源、粮食、贸易与空间底账
├── figures/                 # 全球交通送达能耗科学可视化成图（v1.1 – v1.9）
├── reports/audit_reports/   # 内部查错、底层设计矛盾普查与多轮外部审计报告
├── tools/                   # 交通图复现绘图脚本与数据溯源校验工具
├── AI_DISCLOSURE.md         # AI 辅助生成声明、已知局限与溯源指纹说明
├── NOTICE.md                # 上游第三方公开数据集署名与 ODbL/CDLA 双协议说明
└── LICENSE                  # MITNC-1.0 许可证
```

### 快速运行
1. **启动本地 `world6` 宏观交互模型**：
   ```bash
   pip install -r code/world6/requirements.txt
   python3 code/world6/app.py
   ```
2. **复现 `v1.9` 全球交通能耗图**：从 [Releases `v1.9`](https://github.com/Lee-Shon/GlobalPhysicalEconomy/releases/tag/v1.9) 下载 `global_v19_potential_mid.npz` 后运行：
   ```bash
   python3 tools/plot_transport_energy_map.py \
     --input global_v19_potential_mid.npz \
     --output figures/global_transport_energy_scientific_v1_9.png \
     --version-label v1.9
   ```

---

## 五、许可证与学术伦理

- **原创内容**：本仓库原创代码、抽象工艺库、宏观模型与分析文档采用 **`MITNC-1.0`**（MIT + NO CLAUDE License，详见 [`LICENSE`](LICENSE)）——欢迎全球个人研究者、高校与除 Anthropic, PBC 及其关联方之外的机构自由使用、二次开发与商用。
- **上游开放数据**：各第三方数据集仍受原许可协议约束（详见 [`NOTICE.md`](NOTICE.md)）；基于 OpenStreetMap 衍生的交通栅格遵循 ODbL 1.0。
- **问题反馈**：如发现任何工艺系数、统计口径或模型假设存在偏差，欢迎直接提交 Issue 或 PR 指正。
