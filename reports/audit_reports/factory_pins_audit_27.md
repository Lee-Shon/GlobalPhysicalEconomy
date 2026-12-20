> **[AI-GENERATED AUDIT REPORT | MAY CONTAIN ERRORS | VERIFY-FIRST]**
> 本报告为项目内部人机协作查错记录原件（仅做了本机路径脱敏），公开用于透明展示模型已知缺陷与 AI 幻觉案例。

# 27 条工厂图钉为什么被标出来

2026 年 12 月 16 日复看 · 对照 2023 年基准模型。此次只读查账，未修改工厂库。

**先看第一张表。** 三条“冲突”分别卡在企业、分厂、工程期别。后面三张表列出上一轮标为“确认错”的全部 24 条，按影响计算的主要原因各归一组。一座工厂可以有多个工段钉，不能按 24 家独立工厂来理解。

旧表里有些行已明确写了“全国合计”或“位置大致在这个城市”。这些资料可以用于统计或展示，错误发生在用它们替一家厂选货运路线时。表中“涉及路线”仅数旧程序选过该点的路线记录，包含作为起点和终点的情况。27 条钉共涉及 **620 条不同的旧路线**，部分路线两端都在表内。尚未逐条证明这 620 条路线都错，也没有据此认定现实发生过交易。

点厂名可以查旧钉，点“复核”可查该批的逐钉记录。原表与复核记录均带行号。外部链接包含该批使用的资料及本次补查的来源，个别页面可能已改版。

## 一、3 条还不能确定原来指哪座厂

| 图钉和原表行号 | 旧账怎么记 | 查到了什么，影响哪一步 | 涉及路线 | 核对依据 |
|---|---|---|---:|---|
| [美国 · 小松矿山机械 · 1093](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1093) | 把“小松”和“南密尔沃基矿铲厂”写在同一条。 | 小松的厂在密尔沃基港区，南密尔沃基另有比塞洛斯沿革的卡特彼勒厂。旧记录究竟把小松的地名写错了，还是把另一家厂的公司名写错了？不能擅自替换。 | 65 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L33)、[小松](https://www.komatsu.com/en-us/newsroom/2022/new-milwaukee-manufacturing-facility-celebrated-at-opening-ceremony)、[卡特彼勒](https://www.cat.com/en_ID/news/machine-press-releases/caterpillar-celebrates-130-years-of-earthmoving-innovation-in-south-milwaukee-wisconsin.html) |
| [马来西亚 · 捷普槟城 · 935](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L935) | 把槟城电子制造园区画成一个点。 | 企业资料列出一厂在工业区四期 56 号，二厂在三期 1242 号地块。要查这批产品在哪一厂生产、从哪一厂发货。两个地址可以同时正确。 | 48 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L42)、[捷普分厂表](https://www.jabil.com/dam/jcr%3Ae3be23f8-0285-445a-98be-8bfba4058f0f/jabil-penang.pdf#page=2) |
| [中国 · 沪东中华长兴基地 · 149](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L149) | 只写长兴岛基地，另记了企业的船舶订单份额。 | 二期 2021 年开工，另有既有厂区和 2023 年资产合并，地方政府在 2025 年工作回顾中记载正式搬迁。要按船号、船坞查 2023 年在哪里施工。不能把全公司订单归给二期，也不能断定全岛当年停产。 | 6 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L19)、[开工](https://www.sastind.gov.cn/n10086200/n10086344/c10144941/content.html)、[合并沿革](https://www.shcm.gov.cn/shcm/c03cdf5f-5b21-45a0-98f5-16d9bd334f1f/b4d7ba25-592b-490d-b970-7aee726c94a5/2%E3%80%81%E6%B2%AA%E4%B8%9C%E4%B8%AD%E5%8D%8E%E9%80%A0%E8%88%B9%EF%BC%88%E9%9B%86%E5%9B%A2%EF%BC%89%E6%9C%89%E9%99%90%E5%85%AC%E5%8F%B8%E4%B8%AD%E8%88%B9%E9%95%BF%E5%85%B4%E9%80%A0%E8%88%B9%E5%9F%BA%E5%9C%B0%E4%BA%8C%E6%9C%9F%E5%B7%A5%E7%A8%8B2%E5%8F%B7%E8%88%B9%E5%9D%9E%E6%8E%A5%E9%95%BF%E6%94%B9%E9%80%A0%E9%A1%B9%E7%9B%AE%EF%BC%88%E6%8A%A5%E6%89%B9%E7%A8%BF%E5%85%AC%E7%A4%BA%E7%A8%BF%EF%BC%89.pdf#page=21)、[搬迁](https://shcm.gov.cn/govxxgk/cxz/2026-01-26/78a99e5b-392a-42d2-af12-cb70e61ff1e6.html) |

## 二、3 条在 2023 年算早了

| 图钉和原表行号 | 旧账怎么记 | 查到了什么，影响哪一步 | 涉及路线 | 核对依据 |
|---|---|---|---:|---|
| [泰国 · 奥马冰箱 · 1245](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1245) | 按春武里城市点收货，保温材料运距为零。 | 这座冰箱厂 2026 年才进入试生产。2023 年模型应排除这座收货厂。冷柜另有地址，查到今天的道路距离也无法补出 2023 年订单。 | 2 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L2)、[两厂地址](https://www.homa.cn/contact/)、[试产披露](https://static.cninfo.com.cn/finalpage/2026-11-26/1225690379.PDF) |
| [尼日利亚 · 丹格特炼厂 · 452](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L452) | 旧表有每日 65 万桶设计能力，旧选路把它当作柴油供应地。 | 公司披露 2023 年举行投产仪式，2024 年 1 月开始商业运营。不能按 2023 年常规供方使用，更不能把设计能力当当年产量。 | 52 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L39)、[招股书](https://ipo.dangote.com/prospectus.pdf?lid=jg7wumj2x6xc#page=80) |
| [俄罗斯 · 罗斯托夫新拖拉机厂 · 1213](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1213) | 旧记录指新拖拉机厂，算 2023 年时也能选中。 | 新厂 2024 年 3 月开始运营。同集团此前有其他生产活动，仍需另找能供应 2023 年订单的具体工厂。 | 49 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L41)、[企业时间线](https://en.rostselmash.com/company/about/) |

## 三、13 条把大致位置用得太精确，或套错地址

| 图钉和原表行号 | 旧账怎么记 | 查到了什么，影响哪一步 | 涉及路线 | 核对依据 |
|---|---|---|---:|---|
| [泰国 · Thermaflex 保温材料 · 1500](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1500) | 与奥马、大金共用春武里城市点。 | 地址在 Bang Lamung。两条旧路线都算零公里，城市点无法证明与两家收货厂同址。 | 12 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L1)、[企业地址](https://thermaflex.com/about-thermaflex/contact/) |
| [泰国 · 大金空调 · 1296](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1296) | 从保温材料厂到空调厂算零公里。 | 空调厂在 Klong Tamru，门牌 700/11。与保温材料厂地址不同，实际供货关系还须另证。 | 2 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L3)、[企业名录](https://www.jcc.or.th/company/page/394) |
| [湖北宜昌 · 兴发氯碱 · 251](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L251) | 区级坐标，烧碱产能写 33 万吨／年。 | 复核记录另见 30 万吨／年。年份和装置范围需对齐，两数暂不能互相替代。区级坐标也不能证明与下游零距离。 | 42 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L10)、[园区资料](https://www.xingfagroup.com/index.php/About/struct?id=11) |
| [湖北宜昌 · 兴发草甘膦 · 252](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L252) | 用氯碱工段的同一地区坐标收货。 | 同园区有草甘膦生产，不足以确定两工段间的实际搬运距离。上一行烧碱数字的疑问也不能拿来判这条产能错。 | 7 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L11)、[园区资料](https://www.xingfagroup.com/index.php/About/struct?id=11) |
| [四川射洪 · 天齐碳酸锂 · 207](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L207) | 与氢氧化锂共用园区代表点。 | 已知生产基地，未知工段位置。2026 年披露的年产能不能当 2023 年实产。 | 9 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L12)、[公司披露](https://static.cninfo.com.cn/finalpage/2026-08-28/1225522276.PDF#page=13) |
| [四川射洪 · 天齐氢氧化锂 · 208](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L208) | 从同一代表点接收碳酸锂，算零公里。 | 需确定实际供料路线和厂内搬运方式。即使同厂，也不能凭一个点判定无搬运成本。 | 4 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L13)、[基地资料](https://en.tianqilithium.com/connection/contact.html) |
| [四川绵竹 · 致远碳酸锂 · 262](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L262) | 两种锂盐共用一枚地名坐标。 | 企业披露同一基地有两种产能，不能据此确认实际供料关系。 | 9 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L14)、[企业资料](https://www.cxlithium.com/product/2.html) |
| [四川绵竹 · 致远氢氧化锂 · 263](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L263) | 按同一地名点接收碳酸锂。 | 没有厂内转运和装卸证据，运距应留待核实。 | 4 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L15)、[企业资料](https://www.cxlithium.com/product/2.html) |
| [江苏常州 · 防水设备厂 · 1323](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1323) | 设备厂和防水材料厂使用同一个城市点。 | 设备商自报工厂在前黄工业园，另列商务联系地址。仍缺 2023 年在产和实际发货门证据。 | 8 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L16)、[设备商自述](https://www.made-in-china.com/showroom/gulliver0914/) |
| [江苏常州 · 索普瑞玛防水材料 · 1193](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1193) | 旧路线从上行设备厂到该厂为零公里。 | 企业列出武进区 Changting Road 501 号。未证实同门，也未证实由该设备商供货。 | 2 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L17)、[企业地址](https://soprema.cn/our-locations) |
| [浙江桐乡 · 桐昆恒邦 · 147](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L147) | 把洲泉工业区的地址套给了恒邦。 | 环评分别列出恒邦、洲泉等厂区。要按恒邦厂界和装卸口重新找路，集团总产能也不能直接分给这个点。 | 46 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L6)、[环评](https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web3159/site/old/attach/180313165332246.pdf#page=60)、[年报](https://static.cninfo.com.cn/finalpage/2023-04-22/1216517764.PDF#page=52) |
| [江苏苏州 · 恩德斯豪斯仪表 · 1302](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1302) | 旧点和艾普尔共用路口 311420553。 | 地址在苏虹中路 491 号。两家离旧路口的计算距离相同，原因是两家都使用了相同的苏州代表坐标。 | 42 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L10)、[工厂证书](https://bdih-download.endress.com/file/15434a31619ef6bdff4de43b53204fe0/2020322315003582_8.pdf#page=1) |
| [江苏苏州 · 艾普尔换热器 · 1274](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1274) | 双厂只用一个苏州点，还和仪表厂共用路口。 | 企业列出青丘街 156 号、126 号。要先查具体生产线归哪一厂，才能找发货门。此例不能推断两家有交易。 | 39 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L17)、[企业介绍](https://www.apiheattransfer.cn/about)、[产品资料](https://www.apiheattransfer.com/wp-content/uploads/2024/04/%E5%AE%A2%E6%88%B7%E5%AE%9A%E5%88%B6%E7%AE%A1%E5%A3%B3%E5%BC%8F-%E4%B8%AD%E6%96%87%E7%89%88.pdf#page=12) |

## 四、8 条把办公室、地区或多厂合计当成一家工厂来用

| 图钉和原表行号 | 旧账怎么记 | 查到了什么，影响哪一步 | 涉及路线 | 核对依据 |
|---|---|---|---:|---|
| [奥地利 · Aichelin 工业炉 · 1495](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1495) | 把 Mödling 作为工业炉制造发货点。 | 资料支持当地做工程设计和项目管理，制造装配另有基地。还要查 2023 年当地实际业务，不能据现时分工倒推全年。 | 84 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L28)、[企业地点](https://www.aichelin.com/standorte/aichelin-gesmbh/)、[业务调整](https://www.aichelin.com/en/news-and-events/news/press-release-aichelin-group-strengthens-european-business-with-future-oriented-structure/) |
| [委内瑞拉 · 帕拉瓜纳炼油中心 · 558](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L558) | 每天 94 万桶记在一个综合体点上。 | 这是 Amuay 和 Cardón 两厂合计。可以表示综合体规模，不能当成一个装车点或一家厂的实产。 | 84 | [复核](w1_site_time/w1_verified_sites_batch1.jsonl#L29)、[能源统计](https://www.eia.gov/international/content/analysis/countries_long/venezuela/pdf/venezuela_2024.pdf#page=12) |
| [马来西亚 · 沙巴油棕带 · 451](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L451) | 把全国 1,938 万吨棕榈油产量挂到拉哈达图。 | 原表标明是全国量。产区有种植园、榨油厂、精炼厂、港口，必须先确定具体设施再选发货点。 | 5 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L2)、[当地园区](https://poic.com.my/about-us/) |
| [哈萨克斯坦 · KATCO 矿区 · 1187](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1187) | 把两个矿区合在一起并引用 2024 年产量。 | 矿区合计不指向具体装运点。地图上约 9.92 公里的接路距离也没有对应的实地装运连接证据。 | 5 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L3)、[企业资料](https://cdn.orano.group/orano/docs/default-source/orano-doc/expertises/producteur-uranium/fiches-2023/en_liste_contrats_licences_2023_v1.pdf#page=4) |
| [德国 · 奥尔登堡乳业区 · 287](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L287) | 产能栏有 2024 年德国全国生乳产量 33,777,780 吨。 | 原文还写明没有分到该地区。可以做全国统计，不能说这个点生产了这么多奶，也不能当成收奶站。 | 3 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L4)、[州级资料](https://www.ml.niedersachsen.de/startseite/themen/landwirtschaft/tiere/milchwirtschaft/milchwirtschaft-in-niedersachsen-4782.html) |
| [哈萨克斯坦 · Inkai 矿区 · 1185](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1185) | 将 1 至 3 区统称为同一合资企业的矿区。 | 企业技术报告区分合资矿区和邻近区块。先划清运营范围，不能把整片区域当作同一发货点。 | 0 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L8)、[技术报告](https://www.cameco.com/sites/default/files/documents/Cameco-2024-Inkai-Technical%20Report.pdf#page=111) |
| [卡塔尔 · 拉斯拉凡液化园区 · 1514](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L1514) | 14 条生产线共用一个园区点。 | 多个运营主体、生产线和装船泊位分属不同环节。全园区名义能力不能当某个泊位的发运能力。 | 2 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L15)、[运营方资料](https://www.qatarenergylng.qa/Portals/0/DNNGalleryPro/uploads/2024/11/14/SustainabilityReport2023_EnglishVersion.pdf#page=6) |
| [阿根廷 · 佩尔加米诺大豆 · 11](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L11) | 把全国 2024 年大豆产量 48,213,207 吨挂在一个产区代表点。 | 旧表注明没有分到当地。复核时又把这条大豆钉关联到“玉米产区”，详见下方。地区可以同时种两种作物，必须保留原产品身份。 | 6 | [复核](w6_site_batch2/w6_verified_sites_batch2.jsonl#L18)、[原始产品码](../../v2/初级产地/products.csv#L14510) |

## 再看一条复核时新引入的错配

阿根廷两条记录的地点都叫 Pergamino，产品却不同。

- [原表第 10 行](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L10)为玉米，编号 V2_0009。[第 11 行](../全球抽象工厂钉图-v1/merged_master_pins_v4/global_named_factory_pins_v4.csv#L11)为大豆，编号 V2_0010。两行的统计数据都只代表全国。
- 大豆这一行的 [4,821.3207 万吨](../../v2/初级产地/production.csv#L120666) 对应 [产品码 236，大豆](../../v2/初级产地/products.csv#L14510)。[玉米是 56](../../v2/初级产地/products.csv#L14559)。
- [第二批复核第 18 条](w6_site_batch2/w6_verified_sites_batch2.jsonl#L18)把 V2_0010 连到了“Pampas · partido de Pergamino 玉米产区”。[合并后的候选库](w11_final_signoff/factory_candidate_v2_plus_w6.sqlite)当前生效的关联也这样写，并标作已核实。
- [正式模型输入](../../v6/inputs/world.json.gz)里这条仍是大豆。能确认的是候选库的场址名称与原钉品类不一致，尚无证据表明正式模型已把这批大豆算成玉米。复查时应分别保留地区、作物和年份，不能把一条地区别名当成两种作物的共同产品名。

## 从图钉追到计算结果

- [旧路线第 2229 行](../工厂交通合一-v1/factory_od_pin_level.csv#L2229)把保温材料厂到奥马冰箱厂算成零公里。[第 2231 行](../工厂交通合一-v1/factory_od_pin_level.csv#L2231)又把同一保温材料厂到大金空调厂算成零公里。两次都把城市代表点用成了厂门。奥马还多一层投产年份问题。
- [旧路线第 3351 行](../工厂交通合一-v1/factory_od_pin_level.csv#L3351)从丹格特炼厂出发，原来算出 994.462 公里。[固定订单复算](w8_factorial_impact/W8_IMPACT_RECEIPT.md)在 2023 年排除了这条路线。真正要查的是当年的供货地，不能把运距改成零。

[全批验收原文](w11_final_signoff/FINAL_ACCEPTANCE_RECEIPT.md) · [11 对零公里逐项裁定](w1_site_time/zero_km_pairs_adjudication.md) · [第二批证据](w6_site_batch2/batch2_20pins_evidence_report.md)
