'use strict';
const $=s=>document.querySelector(s),out=$('article'),ctl=$('form'),state=$('#state'),save=$('#save')
const pages={
 place:['现实生活','居民过得怎样','先选地区。通电、清洁炊事和饮水来自不同统计，三项同时具备的人数显示为区间。'],
 living:['生活与工时','同一套生活清单，哪些地方供得起','按居住地和气候折算人均需求，联立能源、劳动和粮食流量。可以换食品参照，或改变住房、工时和贸易条件。'],
 grain:['粮食调度','生产地和去向怎样变化','食用小麦、玉米和大米按来源地重新分配。可关闭贸易方向、削减某产地供给，或恢复历史高峰余量。'],
 gas:['电厂调度','关掉一座电厂，谁能补上','美国 217 座燃气电厂样本，按电力平衡区和月份计算。选定设施停运后，同区其他入样电厂在燃料和出力上限内重新分工。'],
 future:['逐年发展','在建设与等待之间分配资源','从 2023 年未通电人口出发。比较相同年度预算下，搬入城市、培育次中心、原地建设和混合投资的通电进度。'],
 chain:['追溯产品','一件产品需要什么','可直接输入手机、学校、大米、面包、铜矿等常用名称，或从完整编号表选择。用相互依赖的投入系数反推上游用量，查看具名厂址的运输候选和未闭合部分。'],
 value:['价格与协作','谁在付钱，谁在付出劳动','看同一档居民电力如何占用收入，再用实物调度单独检验贸易配对、回程配载及二者的相互影响。'],
 road:['经纬度与修路','接驳路要运多少货才值得建','输入收货点坐标。读取 0.05° 港口送达能耗图，在半径内寻找路网接点，比较沿用原路和新修接驳路的逐年代价。'],
 source:['检验与来源','哪些结果经得住检验','这里列出冻结批次、留出检验与数据指纹。其余页面按本次输入在本机运算，不用插值。']
}
let meta,page='start',last=null,focusISO='IND',request=0
const esc=s=>String(s??'—').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const num=(v,d=2)=>v==null?'—':v.toLocaleString('zh-CN',{maximumFractionDigits:d}),pct=(v,d=2)=>v==null?'—':num(v*100,d)+'%',pop=v=>v==null?'—':v>=1e8?num(v/1e8,3)+' 亿':v>=10000?num(v/1e4,2)+' 万':num(v,0),fixed=(v,d=3)=>v==null?'—':Number(v.toPrecision(d)).toString()
const name=k=>meta.names[k]||k,title=k=>name(k)+' · '+k,bin=['< 10 km','10–30 km','30–100 km','≥ 100 km','无本区城市'],gr={'15':'小麦','31':'稻米','56':'玉米'},paths={base:'不新增',trend:'延续通电速度上限',city:'迁入城市',poly:'多中心',stay:'原地供给',mix:'混合选择'},colors=['#a6afa9','#549cd0','#c17433','#7066ae','#37978e','#103d46']
const box=(t,b)=>'<section><h2>'+esc(t)+'</h2>'+b+'</section>',warn=t=>'<div class="warn">'+esc(t)+'</div>',p=t=>'<p>'+esc(t)+'</p>',details=(t,b)=>'<details><summary>'+esc(t)+'</summary>'+b+'</details>',raw=(t,x)=>details(t,'<pre>'+esc(JSON.stringify(x,null,2))+'</pre>')
const cards=(...a)=>'<div class="cards">'+a.map(([k,v,n])=>'<div><span>'+esc(k)+'</span><b>'+esc(v)+'</b><small>'+esc(n||'')+'</small></div>').join('')+'</div>'
const table=(h,a)=>'<div class="scroll"><table><thead><tr>'+h.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+a.map(r=>'<tr>'+r.map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'+(a.length?'':p('没有可显示的记录。'))+'</div>'
const opt=(a,v)=>a.map(([k,t])=>'<option value="'+esc(k)+'" '+(String(k)==String(v)?'selected':'')+'>'+esc(t)+'</option>').join('')
const select=(t,k,a,v)=>'<label>'+t+'<select name="'+k+'">'+opt(a,v)+'</select></label>',inp=(t,k,v,min=0,max=1e6,step='any')=>'<label>'+t+'<input required type="number" name="'+k+'" value="'+v+'" min="'+min+'" max="'+max+'" step="'+step+'"></label>'
const yn=(t,k,v)=>select(t,k,[[1,'是'],[0,'否']],+v),band=()=>select('工艺系数','band',[['mid','中档'],['narrow','窄档'],['wide','宽档']],'mid')
const regions=()=>Object.keys(meta.names).sort().map(i=>[i,title(i)])
const iso=(key='iso',v=focusISO,label='地区',extra=[])=>select(label,key,[...extra,...regions()],v)
const lane=()=>select('改变贸易方向','lane',[['','不改变'],...meta.pairs.map(([a,b,v])=>[a+'-'+b,name(a)+' → '+name(b)+' · '+num(v,1)+' 千吨'])],'')+inp('通道剩余 %','link',0,0,100)+yn('可动用历史峰值余量','peaks',false)
const cn={TELECOM_SMARTPHONE:'手机',COMPUTING_LAPTOP_PC:'笔记本电脑',SCHOOL:'学校',HOSPITAL:'住院',PRIMARY_CARE:'门诊',CHILDCARE_DAYCARE:'托育',ELDERLY_CARE_ASSISTED:'养老照护',REFINERY:'炼油',GRID_LOSS_MODERN:'居民用电',SOLAR_POWER:'光伏发电',PV_BUILD_V43:'光伏建设',GAS_POWER:'燃气发电',GRID_BUILD_V42:'输电线',ROAD_BUILD:'道路',CEMENT_WORKS:'水泥',COPPER_MINE:'铜矿',COPPER_SMELTER:'铜冶炼',STEEL_INTEGRATED:'钢铁',FLOAT_GLASS:'浮法玻璃',TRACTION_BATTERY_LFP:'磷酸铁锂动力电池',PAPER_MILL:'造纸',RICE_MILL:'大米',WHEAT_MILL:'面粉',BAKERY:'面包',ORCHARD:'水果',CANE_SUGAR_MILL:'食糖',POULTRY_DRESSING_V41:'鸡肉',ICE_CAR_COMPACT:'燃油汽车',HOUSING_BUILD_CONCRETE:'混凝土住房',HEATING_HEAT_PUMP:'热泵供暖',COOLING_SPLIT_AC:'空调制冷',DELIVERED_POTABLE_WATER:'饮用水',WASTEWATER_PLANT:'污水处理',GARMENT_BASIC_KNIT:'针织服装'}
const lookup=(label,key,id,items,v)=>'<label>'+label+'<input name="'+key+'" list="'+id+'" value="'+v+'" autocomplete="off"><datalist id="'+id+'">'+items.map(([k,t])=>'<option value="'+esc(k)+'">'+esc(t)+'</option>').join('')+'</datalist></label>'
Object.assign(cn,{ZINC_REFINERY:'锌冶炼',LEAD_SMELTER:'铅冶炼',SMELTER_GAS_ACID:'烟气制酸'})
function form(){
 const areas=[...new Set(Object.values(meta.area).map(v=>v[0]))].sort().map(k=>[k,k])
 const ref=iso('reference','','参照地区',[['','不指定']])
 switch(page){
 case 'place':return iso()+select('饮水口径','basic',[[0,'安全管理'],[1,'至少基本服务']],0)
 case 'grain':return select('分配顺序','goal',[['fair','先保最短缺群体'],['total','先保总吨数'],['energy','保总量后能源最少'],['hours','保总量后工时最少'],['joint','工时与能源等权']],'fair')+inp('目标量 %','target',100,1,500)+ref+iso('source','','削减供给的产地',[['','无']])+select('受限品类','crop',[['','全部'],...Object.entries(gr)],'')+inp('产地剩余 %','supply',50,0,100)+lane()+inp('工时预算 %','budgetH',100,1,200)+inp('能耗预算 %','budgetE',100,1,200)+yn('重新配对','match',true)+yn('允许回程配载','backhaul',false)+inp('运费能耗与用工系数','freight',1,.01,10)+band()
 case 'living':return iso('focus',focusISO,'查看结果地区')+select('生活清单','level',[['modern','普通现代试案'],['abundant','丰富试案']],'modern')+ref+select('分配目标','goal',[['fair','先提高最低比例'],['total','最大化总份数']],'fair')+inp('每周工时上限','hours',40,0,100)+inp('其余劳动 h/人周','extraWork',0,0,70)+inp('能源预算 %','energy',100,1,150)+inp('预留 %','reserve',10,0,95)+inp('住房 m²/人','area',25,1,200)+inp('用水 L/人日','water',100,1,500)+inp('其他用电 kWh/人年','power',600,0,6000)+inp('年出行人公里','travel',3500,0,40000)+yn('放宽异地生产限制','pooled',false)+yn('三种主粮可等重互替','flex',true)+yn('加入学位、床位与医生约束','skills',true)+lane()+band()
 case 'gas':return select('电力平衡区','area',areas,'CISO')+select('停运电厂','off',[['','无']],'')+inp('新增家庭年购电 kWh','bill',3500,1,30000)+inp('可用燃气 %','gas',100,0,150)+inp('要求发电量 %','demand',100,0,200)+select('出力上限','observed',[[1,'实绩月均峰值'],[0,'冬夏可用容量较低值']],1)+select('燃料单耗','perfect',[[0,'全年平均'],[1,'事后逐月单耗']],0)
 case 'future':return iso('iso','KEN','地区',[['WORLD','全球汇总']])+inp('年数','years',15,5,25,1)+inp('允许迁居比例 %','migration',50,0,100)+inp('年度投入上限 %','budget',1,0,30)+inp('年供电 kWh/人','kwh',600,1,5000)+select('缺电位置假设','incidence',[['uniform','各组按人口分摊'],['far','优先落在远处']],'uniform')+inp('新修路段 %','road',10,0,100)+inp('每段服务人数倍数','scale',1,.01,10)+inp('光伏等效小时','solar',1450,300,3000)+inp('运维成本倍数','maintenance',1,.1,10)+inp('新房 m²/迁入者','moveArea',25,1,100)+band()
 case 'chain':return lookup('产品或工艺编号','process','procs',Object.entries(meta.processes).map(([k,v])=>[k,[cn[k],...v].filter(Boolean).join(' · ')]),'TELECOM_SMARTPHONE')+inp('数量','qty',1,.000001,1e9)+band()+'<label>排除厂址编号，可留空<input type="text" name="off" placeholder="V2_0128"></label>'
 case 'road':return inp('收货地纬度','lat',30.65,-59.999,85)+inp('经度','lon',114.55,-180,180)+select('送出港口','port',[['global','全球合格海港'],['shanghai','上海港组']],'global')+inp('搜索半径 km','radius',35,1,80)+inp('年需求 吨','tonnes',100000,1,1e8)+inp('新路年运力 吨','capacity',200000,0,1e8)+inp('路宽 m','width',5,1,40)+inp('绕行倍数','terrain',1.3,1,6)+inp('运输 MJ/吨公里','rate',.65,.01,8)+inp('建设年数','lead',2,1,15,1)+inp('比较期 年','years',30,2,60,1)+inp('货运能耗预算 %','energyBudget',100,0,150)+inp('每人每年 kg','kg',100,1,10000)+band()
 case 'value':return inp('家庭年购电 kWh','bill',3500,2500,4999)+inp('调度开销倍数','info',1,0,1000)+band()
 default:return ''
 }}
function options(){
 const o=Object.fromEntries(new FormData(ctl))
 if(page==='chain')o.process=Object.keys(cn).find(k=>cn[k]===o.process.trim())||o.process.trim().toUpperCase()
 for(const field of ctl.querySelectorAll('input[type=number]'))o[field.name]=Number(field.value)
 for(const k of ['basic','observed','perfect','flex','skills','pooled','match','backhaul'])if(k in o)o[k]=o[k]==='1'
 for(const k of ['energyBudget','budget','migration','road','gas','demand','target','reserve','energy','budgetH','budgetE','supply','link'])if(k in o)o[k]/=100
 if('lane' in o){
 const [fromISO='',toISO='']=o.lane.split('-'),shock={fromISO,toISO,peaks:+o.peaks,link:o.link}
 delete o.lane;delete o.peaks;delete o.link
 if(page==='living'){o.shock=shock;o.overrides={};for(const k of ['area','water','power','travel']){o.overrides[k]=o[k];delete o[k]}}
 else Object.assign(o,shock)
 }
 return o
}
async function run(){
 const id=++request,k=page
 save.disabled=true;last=null;$('#error').textContent='';state.textContent='正在计算…';out.innerHTML=''
 try{
 const result=await fetch('/'+k,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(options())}).then(r=>r.json())
 if(request!==id)return
 if(result.error)throw Error(result.error)
 last=result;const a=result.result
 if(k==='start'){meta=a;return}
 if(k==='place')focusISO=result.parameters.iso
 if(k==='living')focusISO=result.parameters.focus
 out.innerHTML=render(k,a,result.parameters)
 state.textContent=({source:'冻结记录',place:'本地查询'}[k]||'已重新求解')+' · '+result.seconds+' 秒'
 save.disabled=false
 }catch(e){if(request===id){state.textContent='未取得结果';$('#error').textContent=String(e.message||e);console.error(e)}}
}
function show(k){
 page=k;const [label,t,desc]=pages[k]
 $('#tag').textContent='2023   /   '+label;$('h1').textContent=t;$('#intro').textContent=desc
 for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-current',b.dataset.page===k)
 ctl.innerHTML=form()+(k==='source'?'':'<button type="submit">'+(k==='place'?'查看地区':'重新求解')+'</button>')
 if(k==='gas')gasOptions()
 window.scrollTo(0,0);run()
}
function gasOptions(){
 let area=ctl.elements.area.value
 ctl.elements.off.innerHTML=opt([['','无'],...Object.entries(meta.area).filter(([k,v])=>v[0]===area).sort((a,b)=>b[1][2]-a[1][2]).map(([k,v])=>[k,v[1]+' · '+k+' · '+num(v[2])+' MW'])],'')
}
ctl.onsubmit=e=>{e.preventDefault();run()}
ctl.oninput=e=>{
 request++;state.textContent='条件已改，请重新计算';save.disabled=true;last=null;out.innerHTML='';$('#error').textContent=''
 if(page==='gas'&&e.target.name==='area')gasOptions()
 if(page==='living'&&e.target.name==='level'){
 const v=e.target.value==='abundant'?[55,180,1800,12000]:[25,100,600,3500];['area','water','power','travel'].forEach((k,i)=>ctl.elements[k].value=v[i])
 }
 if(page==='place'&&e.target.name==='iso')run()
}
save.onclick=()=>{
 if(!last)return
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:'application/json'}))
 a.download='世界模型-'+page+'-'+Date.now()+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
out.onclick=e=>{
 const i=e.target.dataset.iso
 if(i&&page==='place'){ctl.elements.iso.value=i;run()}
}
const bars=rows=>rows.map(([n,v])=>'<div class="bar"><span>'+esc(n)+'</span><div><i style="width:'+Math.min(100,v||0)+'%"></i></div><b>'+(v==null?'—':num(v)+'%')+'</b></div>').join('')
const groupNames=['通电','清洁炊事','饮水'], legend=items=>'<div class="legend">'+items.map(([t,c])=>'<span style="--c:'+c+'">'+esc(t)+'</span>').join('')+'</div>'
function map(a,sel){
 const dots=Object.entries(a.distribution).sort((a,b)=>b[1][3]-a[1][3]).map(([k,[lo,hi,ok,n]])=>{
 const [lon,lat]=meta.points[k]
 const c=ok?(lo<.4?'#c27036':lo<.8?'#92b399':'#126657'):'#b0bdc3'
 return '<circle data-iso="'+k+'" cx="'+(400+lon*2.1)+'" cy="'+(178-lat*1.95)+'" r="'+(k===sel?11:3+Math.sqrt(n/1.44e9)*14)+'" fill="'+(k===sel?'#804ca5':c)+'" opacity=".91"><title>'+esc(title(k)+'  '+pct(lo)+' – '+pct(hi))+'</title></circle>'})
 return '<svg viewBox="0 0 800 330" class="chart" aria-label="按人口中心定位的地区点图">'+[30,80,130,180,230,280].map(v=>'<path stroke="#ebf0eb" d="M10 '+v+'H790"/>').join('')+dots.join('')+'</svg>'+legend([['下界 < 40%','#c27036'],['40–80%','#92b399'],['≥ 80%','#126657'],['指标有缺','#b0bdc3'],['当前地区','#804ca5']])
}
function lines(series){
 const max=Math.max(1,...Object.values(series).flat()),n=Object.values(series)[0].length
 return '<svg class="chart" viewBox="0 0 750 240">'+[0,1,2,3,4].map(q=>'<path d="M85 '+(203-45*q)+'H734" stroke="#e7ede8"/><text x="76" text-anchor="end" y="'+(207-45*q)+'">'+pop(max*q/4)+'</text>').join('')+Object.entries(series).map(([k,l],j)=>'<polyline stroke-width="'+(j===5?2.6:2.2)+'" '+(j===5?'stroke-dasharray="7 5"':'')+' stroke="'+colors[j]+'" fill="none" points="'+l.map((z,i)=>(85+645*i/(n-1))+','+(203-180*z/max)).join(' ')+'"/>').join('')+Array.from({length:n},(_,i)=>i%Math.ceil(n/7)?'':'<text x="'+(85+645*i/(n-1))+'" y="229" text-anchor="middle">'+(2023+i)+'</text>').join('')+'</svg>'+legend(Object.values(paths).map((s,i)=>[s,colors[i]]))
}

function smelterLedger(g){
 if(!g)return ''
 const rows=[]
 const grams=x=>x>0&&x<.00001?fixed(x*1000,3):num(x*1000,2)
 if(g.direct)rows.push(['本批金属与直接购酸',g.direct])
 rows.push(['整条链（含上游）',g.chain])
 return box('冶炼烟气去了哪里 · 按二氧化硫克数计算',
  (g.direct?p('本批向烟气制酸工艺购酸 '+fixed(1000*g.direct.requestedAcidKg,7)+' 克。每克酸需要 '+fixed(g.kgPerKgAcid,6)+' 克二氧化硫。其他工艺供的酸单列。两行范围重叠，不能相加。'):'')+
  table(['范围','产生','制酸需要','最多可用','至少还缺去向','至少另需气源'],
    rows.map(([label,r])=>[label,...[r.producedKg,r.requiredKg,r.maxMatchedKg,r.minUnplacedKg,r.minShortKg].map(grams)]))+
  (g.chain.minShortKg>0?warn('链内气源不足。按气源上限最多支持制酸 '+fixed(g.chain.maxSupportedAcidKg*1000,6)+' 克，计划需要 '+fixed(g.chain.requestedAcidKg*1000,6)+' 克。能耗按原计划显示。'):'')+
  warn('按配方假设铜、铅、锌的合格烟气都可供这一项制酸需求使用。实际接收量和余气去向未知。余气不计作已排放或已处理，能耗沿用原配方，未补算余气处理。')+
  p('下表的制酸用气是同一笔总需求，不能再加一次。'))
}
function render(k,a,o){
 if(k==='place'){
  const r=a.raw,z=a.observation,w=a.world
  if(!z)return warn(title(o.iso)+' · '+r.status+'。无正人口格或无常住人口口径，保留在名录，不能推断所有服务都为零。')+raw('原始记录',r)
  const f=r.fbs['2023']||{},e=r.energy['2023']||{},l=z.labor
  const survey=(v)=>v?num(v.value)+' ('+v.year+')':'—'
  const fields={'SH.STA.SMSS.ZS':'安全卫生服务 %','IT.NET.USER.ZS':'使用互联网 %','SH_UHC_SCI':'全民健康服务覆盖指数','SH.MED.BEDS.ZS':'千人病床','SH.MED.PHYS.ZS':'千人医生','SE.PRM.ENRL':'小学在校人数','SE.SEC.ENRL':'中学在校人数','EN.POP.SLUM.UR.ZS':'城镇贫民区人口 %','SN.ITK.MSFI.ZS':'中重度食物不安全 %','SG.TIM.UWRK.FE':'女性无酬家务与照护占全天 %','SG.TIM.UWRK.MA':'男性无酬家务与照护占全天 %','EN.ATM.PM25.MC.M3':'PM2.5 暴露 μg/m³','AG.LND.ARBL.HA':'可耕地 ha','ER.H2O.FWST.ZS':'淡水压力 %','IS.RRS.PASG.KM':'铁路客运 百万人公里'}
  return cards([title(o.iso),pop(z.pop),'人口账 · 2023 为主'],['三项同时具备',pct(z.joint.lower,1)+' – '+pct(z.joint.upper,1),z.joint.complete?'只知道各项比例':'至少一项缺测'],['可供食物热量',num(z.kcal,0),'千卡 / 人日，非实际摄入'],['就业者每周工时',num(z.hours),'2023 · 小时 / 就业者'])+
  '<div class="box">'+box('世界分布 · 选点切换',map(a,o.iso)+p('点在各统计单元人口重心，大小随人口增加。没有记录的服务保持未知。'))+
  box('地区内部差异',bars(groupNames.map((n,i)=>[n,z.joint.values[i]]))+table(['口径','通电 %','清洁炊事 %','饮水 %'],[['农村',...z.rural.values.map(v=>num(v,1))],['城市',...z.urban.values.map(v=>num(v,1))]])+p('城乡按统计原表划分。下方距离组独立计算，不能把农村比例套到远距组。')+p('非正规就业占比 %　'+survey(l.informal)+'　·　时薪美元　'+survey(l.wage)+'　·　最近周工时　'+survey(l.hours)))+'</div>'+
  box('距本区名录城市的球面距离',table(['组别','居民','正人口格','平均 km','供暖度日','制冷度日'],z.groups.map(v=>[bin[v.bin],pop(v.pop),num(v.cells),num(v.km),num(v.hdd),num(v.cdd)]))+p('2023 年温度与 18°C 的日平均温差累计。按 2025 城市点作距离参照，未测道路通行。'))+
  '<div class="box">'+box('生活与资源 · 最近可用值',table(['指标','数值','年份'],Object.entries(fields).map(([i,t])=>{const y=Object.keys(r.wdi[i]||{}).filter(y=>+y<=2023).sort().pop();return [t,num(r.wdi[i]?.[y]),y]}))+p('户均人口 '+num(r.hh_size)+'　住房面积 m²/户 '+num(r.floor_m2_household)+'。缺少家庭联合调查，不能还原个人空闲时间。'))+
  box('食物来源 · FAO 2023',table(['食物','kg/人年','千卡/人日','蛋白 g/人日'],Object.entries({'2901':'合计','2511':'小麦','2514':'玉米','2807':'稻米原粮当量','2911':'豆类','2914':'植物油','2918':'蔬菜','2919':'水果','2943':'肉类','2949':'蛋','2948':'奶','2960':'水产'}).map(([c,n])=>[n,num(f[c]?.kg),num(f[c]?.kcal),num(f[c]?.protein)]))+p('电力需求 '+num(e.electricity_demand)+' TWh　净进口 '+num(e.net_elec_imports)+' TWh。电力来源和粮食供需分项见原表。'))+'</div>'+
  details('进口方记录的贸易联系 · 所有用途',table(['起点','终点','原品类','千吨','来源旗标'],a.trade.map(x=>[name(x[0]),name(x[1]),gr[x[2]],num(x[4],3),x[5]])))+
  details('本区具名厂址 · 记录可能跨年',table(['编号','设施','工艺','产能原文'],a.pins.map(v=>[v.pin_id,v.facility_name,v.factory_id,v.annual_capacity_value])))+
  box('全体居民与未知部分',p('保留 '+pop(w.population)+' 人，三项齐全的 '+w.completeN+' 个单元覆盖 '+pop(w.completePop)+' 人。其余 '+pop(w.population-w.completePop)+' 人至少一项缺测。利用已知比例求交集，全球同时具备者可在 '+pop(w.jointMin)+' 到 '+pop(w.jointMax)+' 人之间。')+
  table(['按居民加权的所在地区指标','第 10 百分位','中位','第 90 百分位','缺测人口'],Object.entries(a.quantiles).map(([i,v])=>[({hours:'就业者周工时',kcal:'食物供应千卡',protein:'蛋白克数',internet:'互联网 %',poorDiet:'食物不安全 %'})[i],...v.map(x=>num(x)),pop(a.missing[i])]))+p('分位数描述居民所在地区的均值，周工时也使用居民权重。不能当成个人之间的分布。'))+raw('本区统计原表与来源键',r)
 }
 if(k==='grain'){
 const rows=a.rows.filter(r=>r.short>.0001).sort((u,v)=>u.ratio-v.ratio)
 return cards(['短缺量 · 千吨',num(a.shortKt,3),'覆盖 '+num(a.trackedKt,0)+' 千吨基准食用量'],['最低达标比例',pct(a.minShare),'按统计单元与谷物逐项比较'],['模型工时 · 百万小时',num(a.hoursMh,3),'基准 '+num(a.baseHoursMh,3)],['一次能耗 · TJ',num(a.energyTJ,1),'基准 '+num(a.baseEnergyTJ,1)])+
 warn(a.comparable?'同品类、同数量。减少 '+num(a.baseHoursMh-a.hoursMh,3)+' 百万小时和 '+num(a.baseEnergyTJ-a.energyTJ,2)+' TJ。未验证实际质量、安全和时效等价，不能归因为市场损耗。':'有短缺或目标发生变化。少交付带来的消耗下降不能计成节约。')+
 box('受影响的食物供给',p('产量、进出口、库存和国内供给五项中有 '+a.incompleteBalance+' 组缺项。另有 '+a.balanceAlerts.map(([i,c,v])=>name(i)+gr[c]+'差 '+num(v)+' 千吨').join('、')+'，争议量已从可调产出中扣除。')+p(a.regionsShort+' 个单元出现缺口，区内共 '+pop(a.populationInShortRegions)+' 人。这是所在地人口，缺少户内分配证据。')+table(['地区','品类','目标 千吨','供给 千吨','缺口 千吨','比例','千卡变化/人日'],rows.map(v=>[title(v.iso),gr[v.crop],num(v.target),num(v.served),num(v.short),pct(v.ratio),num(v.kcalChange,3)])))+
 box('起运与到达 · 按绝对变化量排序',p('三类食品共用方向容量。距离是人口重心间球面距离，成本按陆海分段假设折算。未识别来源的 '+num(a.lockedKt,1)+' 千吨留在原地。')+
 table(['生产地','接收地','品类','基准 千吨','新解 千吨','变化 千吨','球面 km'],a.flows.slice(0,200).map(v=>[name(v.origin),name(v.dest),gr[v.crop],num(v.q,4),num(v.kt,4),num(v.delta,4),num(v.km,0)]))+p('表中只显示前 200 项。导出保留全部 '+a.flows.length+' 条流量。'))+
 details('各地生产与分配',table(['地区','食品','原供给','新供给','可调产量上限基准','新产出','固定来源'],a.rows.map(v=>[title(v.iso),gr[v.crop],num(v.base),num(v.served),num(v.origin),num(v.output),num(v.locked)])))+raw('约束与最优性核对',{certificate:a.certificate,duals:a.duals,balanceAlerts:a.balanceAlerts})
 }
 if(k==='living'){
 const t=a.totals,r=a.country[o.focus],missing=t.basketPop-t.hoursPop
 return cards(['清单折算工时',num(t.weekly)+' h/周','按就业人数分摊，家务未计全'],['已分配最低份额',pct(t.min,3),'优先保障时最高 '+pct(a.floor,3)],['总供应折合',pop(t.served)+' 份','一人一年为一份，允许分割'],['求解覆盖人口',pop(t.coveredPop),'缺资源或气候的地区另列'])+
 warn((a.pooled?'已放宽为全球共用预算，仅家用电、冷暖与炊事用电留在本地。未验证跨境产能与运输。':'将全部投入算在消费地，未按真实生产地还原。')+'清单工时不能回答全社会工作周。把遗漏劳动从 0 改为每名居民每周 10 小时再算。主粮互替仅按成品重量。未接入的 '+a.missingFood.length+' 项粮食约束放松处理，未据此认定可交付。')+
 box(title(o.focus)+' · 分组结果',!r?p('无正人口格'):p('清单工时 '+num(r.week)+' 小时/就业者周。'+(r.gaps.length?'未参加分配，缺 '+r.gaps.join('、'):'按原清单全部就地承担时最紧的是'+({h:'工时',power:'用电',mj:'一次能源'})[r.bottleneck]+'，计入其他限制后平均可供 '+pct(r.fraction)+'。'))+(a.interval?p('保持前两项分配目标，最后再选短路线之前，本区可得到 '+pct(a.interval.lo,4)+' 至 '+pct(a.interval.hi,4)+'。这段变化无需改变总体最优值。'):'')+table(['距城市','居民','清单 h/人年','用电 kWh/人年','一次能耗 GJ/人年','新解份额'],r.groups.map(g=>[bin[g.bin],pop(g.pop),num(g.h),num(g.power),num(g.mj/1000),pct(g.fraction)])))+
 box('哪些地区最受限',table(['统计单元','居民','周工时小计','平均供给份额','就地承担压力或缺口'],Object.entries(a.country).sort((a,b)=>(a[1].fraction??2)-(b[1].fraction??2)).map(([k,c])=>[title(k),pop(c.pop),num(c.week),pct(c.fraction),c.gaps.join('、')||({power:'电力',mj:'一次能源',h:'工时'})[c.bottleneck]])))+
 details('清单与参照的实际映射',p('参照地只替换可查到的食品数量和联网比例。教育按年龄、冷暖按当地气候。其他项目沿用试案。')+table(['项目','数量','单位'],Object.entries(r?.groups[0]?.inputs||{}).map(([k,v])=>[cn[k]||k,num(v,4),meta.processes[k]?.[1]]))+p('以上是该地首个距离组。导出含所有分组和全国上限。'))+raw('当前地区与缺失限制',{mapped:a.mapped,focus:r,missing:a.missing,food:a.missingFood,skills:a.skillsGap,cert:a.cert,routeCert:a.routeCert})
 }
 if(k==='gas'){
 const s=a.solved,t=s.totals,d=Object.fromEntries(a.facilities.map(f=>[f.id,f]))
 return cards(['未满足 MWh',num(t.short),s.units+' 座电厂共享月度燃气'],['原发电量 TWh',num(t.base/1e6,3)],['新发电量 TWh',num(t.served/1e6,3)],['燃料变化',pct(t.modelFuel/t.actualFuel-1),'与 2023 实际燃料量相比'])+
 warn('月均排序没有模拟小时爬坡、备用和输电限制。即使按月足额交付，也不能保证每小时都有电。'+(t.comparable?'':'交付量已变，不能计作等服务节约。'))+
 box('月度供电与边际燃料',table(['月份','要求 MWh','供给 MWh','缺口 MWh','燃料 百万MMBtu','多发 1 MWh 需 MMBtu'],s.months.map(v=>[v.month,num(v.requested,1),num(v.served,1),num(v.short,1),num(v.modelFuel/1e6,3),num(v.additionalMMBtu,3)])))+
 box('在这个调度区多供一户电',p('要求每月均匀交付，全年 '+num(a.service.bill)+' kWh。再解一次后，现有供给不减还能多给 '+num(a.service.newService)+' kWh，多烧 '+num(a.service.gas,4)+' 百万英热单位天然气。若让这户优先，将挤占其他用户 '+num(a.service.displaced)+' kWh。')+
 p('按 2023 美国居民电价月值中位数约 '+num(a.service.priceUSD)+' 美元，折合全国雇员平均工资 '+num(a.service.buyH)+' 小时。通用电网工艺折算 '+num(a.service.physical.h,4)+' 生产工时、'+num(a.service.physical.mj/1000)+' GJ，其中资本 '+num(a.service.physical.capital/1000)+' GJ。全国电价、线损和通用工艺均是参照，未取得该户实际账单或效用。')+
 table(['月份','可新增 kWh','优先时挤占 kWh','新增燃料 MMBtu'],a.service.monthly.map(v=>[v.month,num(v.possibleKwh),num(v.displacedKwh),num(v.extraGas,4)])))+
 box('电厂逐月计划',table(['月','电厂','编号','原 MWh','上限 MWh','新 MWh','变化 MWh','热耗率'],s.plan.slice().sort((a,b)=>Math.abs(b.mwh-b.base)-Math.abs(a.mwh-a.base)).map(v=>[v.month,d[v.id].name,v.id,num(v.base),num(v.cap),num(v.mwh),num(v.mwh-v.base),num(v.rate,3)])))+raw('原始发电量、燃料和容量',a.facilities)
 }

 if(k==='future'){
 const world=o.iso==='WORLD',data={}
 for(const k in paths)data[k]=world?Object.entries(a.series[k]).map(([y,v])=>({...v,year:y,build:{h:v.build_h,mj:v.build_mj},op:{h:v.op_h,mj:v.op_mj}})):a.paths[k].series
 const mix=data.mix.at(-1)
 return cards(['起点未通电',pop(data.base[0].missing),'2023 年，延续情景冻结存量'],['混合方案新增',pop(mix.connected),mix.year+' 年'],['仍未覆盖',pop(mix.missing),'人口固定，无预支产能'],['迁居',pop(mix.moved),'按已投运项目计'])+
 warn('历史参照按 2018 至 2023 年通电率增幅设累计上限，仍要经过建设。各方案是通电扩展压力试验。人口位置、建设规模、迁入意愿与成本为情景假设，多中心只近似为次中心孵化。供电按年计，未保证小时可靠性。'+(world?'有 '+a.gaps.length+' 个正人口单元缺少必要基准。':a.target<1?'当地通电率已报 100%，可切换到肯尼亚或其他地区。':''))+
 box('累计新增供电人数',lines(Object.fromEntries(Object.entries(data).map(([k,v])=>[k,v.map(x=>x.connected)]))))+
 box('累计代价与供电年数',table(['方案','新增人数','人年','建设 百万h','运行 百万h','一次能源 TJ'],Object.entries(data).map(([k,r])=>[paths[k],pop(r.at(-1).connected),pop(r.reduce((n,v)=>n+v.connected,0)),num(r.reduce((n,v)=>n+v.build.h,0)/1e6),num(r.reduce((n,v)=>n+v.op.h,0)/1e6),num(r.reduce((n,v)=>n+v.build.mj+v.op.mj,0)/1e6)])))+
 Object.entries(data).map(([k,r])=>details(paths[k]+' · 逐年结果',table(['年份','投运人数','建设涉及人数','迁居人数','未通电','建设 万h','运维 万h','供电 GWh'],r.map(v=>[v.year,pop(v.connected),pop(v.construction),pop(v.moved),pop(v.missing),num(v.build.h/1e4),num(v.op.h/1e4),num(v.deliveredKwh/1e6)])))).join('')+
 (world?raw('缺基准地区',a.gaps):raw('投资地点、建设时间及分组参数',{plans:a.paths.mix.projects,limits:a.limits,groups:a.groups,cert:a.paths.mix.cert}))
 }
 if(k==='chain'){
 const t=a.totals
 return cards([cn[a.key]||a.item,num(a.qty,4)+' '+a.unit,a.key],['累计人时',fixed(t.h,5),'按联产品分摊'],['一次能耗 MJ',fixed(t.mj,5),'其中资本 '+fixed(t.capital,4)+' MJ'],['气候影响 kg CO₂e',fixed(t.carbon,5),'沿用工艺包边界'])+
 warn('循环分摊覆盖 '+a.activities.length+' 个正活动项。联产品分摊比例 '+pct(a.allocatedShare)+'。增产还要检验整批联产、库存和瓶颈。原表标记的截断投入 '+(a.cuts==null?'未登记':a.cuts.length+' 项')+'。')+
 box('生产与购买',p(a.price?'美国 2023 年 '+a.price.spec+'　按中位单价折合 '+num(a.price.price*a.qty,3)+' 美元，按就业工资样本折合 '+num(a.buyH,4)+' 小时。规格是参照，购买时间与工艺工时的差不能视作损耗。':'没有可直接对照的美国居民零售价，未使用旧版预测价格。')+
 p('按已解析投入解释的上游工时 '+fixed(a.upstream.h,5)+' 小时，剩余 '+fixed(a.unallocatedResidual.h,5)+' 小时。剩余量可能含尚未解析的投入。'))+
 box('本级投入 · 已按份额折算',table(['物品','单位','数量','上游工艺'],a.parts.map(([k,i,u,v])=>[i,u,fixed(v,5),k])))+
 smelterLedger(a.smelterGas)+
 box('已追至的原料和边界投入',table(['物品或资源','单位','数量'],a.raw.map(([i,u,v])=>[i==='SO2_SMELTER_GAS'?'制酸用二氧化硫（总需求）':i,u,fixed(v,6)])))+
 details('各工艺活动量',table(['工艺','数量','单位'],a.activities.map(([k,v,u])=>[k,fixed(v,5),u])))+
 box('可查厂址之间的运输候选',p('逐对独立选低能耗候选。排除厂址会换候选或形成缺口。相邻环节未必同址，'+a.missingPairs.length+' 对缺少路线，未并入整条链的能耗。')+
 table(['货物','发出地','接收地','主要方式','估计 km','能耗 MJ'],a.routes.map(v=>[v.product,v.a+' '+v.src,v.b+' '+v.dst,v.mode,num(v.km,1),fixed(v.mj)])))+
 raw('中档单批毛输出、截断与复算残差',{gross:a.batch,unclosed:a.cuts,missingRoutes:a.missingPairs,residual:a.balance,iterationDiff:a.iterationDiff})
 }
 if(k==='road'){
 const b=a.options[0],r=a.scenarios,keep=r.keep,q=r.build
 const pt=l=>l.map(v=>num(v,4)).join('，')
 return cards(['原送达 MJ/吨',num(a.base,1),a.flag===1?'路网赋值':'含无路接驳推算'],['候选新送达 MJ/吨',num(b?.alternative,1),'含接驳路运输'],['等量回本 吨/年',num(b?.breakEvenTonnes,0),'含建设和每 12 年翻修'],['净节能 TJ',b&&Math.abs(keep.tonnes-q.tonnes)<.001?num((keep.totalMJ-q.totalMJ)/1e6,3):'—','只在两案交付量相同时显示'])+
 warn('用于筛选勘察地点。地形、桥隧、用地、实际流量和旧路容量尚未核实。没有把新增道路提前记入固定世界。新路建设用能另列，送货预算只约束运营。')+
 box('从海港送至格心 · 经度、纬度 '+pt(a.center),p('港口至收货地的估计，不能反推运出成本。分辨率 0.05°，修路前后可更换起运港。'+(b?'最佳候选起点 '+pt(b.start)+'。新建 '+num(b.km)+' 公里，建设与翻修总计 '+num(b.installedH,0)+' 工时、'+num(b.installedMJ/1e6)+' TJ。':'半径内未找到可降低单位运耗的陆地接点。'))+
 table(['方案','交付 万吨','总能耗 TJ','末年折合人数'],Object.entries(r).map(([k,v])=>[k==='build'?'加接驳路':'沿用原路',num(v.tonnes/1e4),num(v.totalMJ/1e6),pop(v.series.at(-1).delivered)]))+p('按给定公斤数折算，无法确认这些人实际居住在此处。'))+
 Object.entries(r).map(([k,v])=>details((k==='build'?'新建':'沿用')+' · 年度调度',table(['年份','旧路 吨','新路 吨','欠交 吨','施工 TJ','运输 TJ','折合人数'],v.series.map(t=>[t.year,num(t.old),num(t.direct),num(t.short),num(t.worksMJ/1e6,3),num(t.freightMJ/1e6,3),pop(t.delivered)])))).join('')+
 box('候选路段 · 优先交付，再比较总能耗',table(['起点经纬度','路长 km','至起点 MJ/吨','至终点 MJ/吨','回本 吨/年','足额运输净节能 TJ'],a.options.map(v=>[pt(v.start),num(v.km),num(v.upstream),num(v.alternative),num(v.breakEvenTonnes,0),num(v.netMJ/1e6)])))+raw('底图指纹与造价依据',{r64:a.mapHash,buildMJ_m2:a.buildMJ,renewMJ_m2:a.renewMJ})
 }
 if(k==='value'){
 const v=a.prices,e=a.effects.effects,h=e.hoursMh,j=e.energyTJ
 return cards(['同量节省 · 百万小时',num(h.net,4),'负值表示净增加'],['同量节省 · TJ',num(j.net,2),'仅食用主粮联系'],['工时交互 · 百万小时',num(h.interaction,3),'联合效果减两项单独效果'],['可归因市场的比例','未识别','缺少现实制度对照'])+
 box('协作机制 · 相同食用吨数',table(['机制','百万小时','TJ','反向配对千吨'],Object.entries({'00':'冻结分配','10':'重配去向','01':'只配回程','11':'联合优化'}).map(([k,n])=>{const b=a.effects.runs[k];return [n,num(b.hoursMh,4),num(b.energyTJ,3),num(b.pairedKt,2)]}))+p('年度逆向吨数是可配对上限。额外调度有成本，开销倍数调到 100 可检验工时节省是否消失。'))+
 box('2023 年居民电价与收入负担',p('按两半年简单均值计，家庭购电 '+v.bill+' kWh。采用 2024 调查的上年等值收入中位数。税前后差额可能为负。工资是雇员平均时薪。物理投入按本地发电结构和线损估计，未复原跨境电源。')+
 table(['地区','欧元/kWh','含税账单 €','税费差 €','收入中位数 €','收入占比','购买小时','发电工时','一次能耗 GJ'],v.rows.map(r=>[title(r.iso),num(r.price,5),num(r.EUR),num(r.tax),num(r.median),pct(r.share),num(r.buyH),num(r.h,4),num(r.mj==null?null:r.mj/1000)])))+
 box('每次留出一个地区预测电价',table(['解释变量','样本','平均绝对误差 €/kWh','误差最大地区'],Object.entries(v.tests).map(([k,r])=>[({constant:'常数基准',energy:'能量',labor:'劳动',income:'收入',combined:'三项共同'})[k],r.n,num(r.mae,5),name(r.worst[0])])))+
 raw('机制贡献与交互分摊',e)
 }
 const v=meta.review.validation,u=meta.review
 return cards(['输入覆盖','250 个单元','248 个 M49，两个另行拆分'],['人口网格',num(u.world.cells),'未将城市人口重复相加'],['燃料检验',pct(v.fuel.forecast),'按绝对误差总和 / 实测总量'],['粮食检验',num(v.food.trend),'千卡 / 人日，平均绝对误差'])+
 box('把清单工时和现实放在一起',p('同样的 '+u.hoursComparison.n+' 个地区，按就业人数加权，实际就业周工时为 '+num(u.hoursComparison.observed)+' 小时，试案按清单核到 '+num(u.hoursComparison.trial)+' 小时。两边的产品、劳动范围和服务水平不同。差额不能当成可省工时。'))+
 box('留出 2024 年',p(v.n+' 座美国电厂，已知 2024 发电量，使用 2023 各厂燃料单耗，误差 '+pct(v.fuel.forecast)+'。统一中位单耗为 '+pct(v.fuel.naive)+'。不能据此验证停机情景。')+p(v.foodN+' 个统计单元的食物供应量，用 2021–2023 趋势外推误差 '+num(v.food.trend)+'，直接沿用上年误差 '+num(v.food.recent)+'。趋势落败。')+p('通电率低于 100% 的 '+u.access.gapN+' 个地区，沿用现状误差 '+num(u.access.frozenGap,3)+' 个百分点，延续五年非负趋势误差 '+num(u.access.trendGap,3)+' 个百分点。仅检验进度参照。'))+
 box('冻结情景 · 非现场求解',table(['情景','2038 迁入城市','多中心','原地','混合'],Object.entries(u.paths).map(([k,v])=>[({central:'中心假设',remote:'缺口在远处',thin:'低流量高修路',lowMove:'最多迁入 5%',fullMove:'最多迁入 100%'})[k],...['city','poly','stay','mix'].map(i=>pop(v.world[i]))])))+
 warn('世界整体可持续上限、市场因果份额和人人可行的工作周均未得到验证。输入散列校验与算法收敛各有独立记录。')+raw('原件链接、单位与 SHA-256',a)+raw('批量情景与验证记录',u)
}
;(async()=>{await run();if(!meta)return
 $('nav').innerHTML=Object.entries(pages).map(([k,v],i)=>'<button data-page="'+k+'"><i>0'+(i+1)+'</i>'+v[0]+'</button>').join('')
 $('nav').onclick=e=>{const b=e.target.closest('button');if(b)show(b.dataset.page)}
 show('place')
})()
