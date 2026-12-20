// Blender plates are embedded by the offline packager.
const album=$('album'), pictures=JSON.parse($('photos').textContent)
$('photos').remove()
const plates=[
[1,'614119172','行政楼','南立面与花径'],[15,'614119172','行政楼','西南侧俯瞰'],[11,'southgate','南门','茶山牌坊'],
[12,'1492101744','奥冠 · 综合体育馆','紫荆路沿线三馆'],[13,'1492101746','树伞广场','奥冠 · 骑楼与格栅'],
[18,'nonglin','农林讲习所门楼','洪泽湖畔 · 复建门楼'],[20,'qilinfield','启林北试验田','田垄、水渠与温棚'],
[5,'317102401','西园','华山 · 弧形露台'],[6,'317102400','绿榕园','主区 · 拱窗与转角'],
[7,'205495147','芷园','泰山 · 蓝色楼梯塔'],[17,'205495147','芷园 · 入口','外部楼梯与格栅'],[8,'613936879','莘园','燕山 · 退入式柱廊'],
[19,'613936879','莘园 · 入口','春晖园与莘园'],[9,'205491391','荷园','启林南 · 东南侧通高柱廊'],[21,'205491391','荷园 · 门廊','面向启林南路'],[10,'4540665445','稻香园','启林北 · 外廊与天井'],
[16,'4540665445','稻香园 · 外廊','二层露台与临街座椅'],[4,'zijing','紫荆桥','树木园至泰山'],[2,'614119155','5 号楼','校史馆西侧门廊'],
[3,'205489317','红满堂','灰白穹顶与环形拱壳'],...marks.filter(q=>q.section).slice(0,25).map((q,k)=>[22+k,q.key,q.name,q.units||q.kind]),[47,'taishan','泰山运动场','白色拱顶 · 蓝色弯道内区'],[48,'huashan','华山运动场','西侧看台与跳高垫'],[49,'liuyi','六一运动场','北弯道内的篮球场'],[50,'qilin','启林南运动场','蓝色跑道与东侧球场'],
[51,'400487945','农学院 · 入口','永根路方向 · 东面门厅'],[52,'1005782929','生命科学学院 · 入口','北侧塔楼与连廊'],
[53,'taishan','泰山 · 主席台','拱形桁架和彩色座区'],[54,'northcourts','启林北球场','匹克球、排球和篮球'],[55,'huashan','华山 · 看台','分段座席与遮阳棚'],[56,'liuyi','六一 · 看台','东侧阶梯与跳远道'],[57,'qilin','启林南 · 看台','低阶露天看台'],[14,'all','五山校区','全校鸟瞰']
].filter(d=>pictures[d[0]])
let showing=0
function displayPlate(i){
 showing=(i+plates.length)%plates.length
 const [id,key,title,caption]=plates[showing]
 $('photo').src='data:image/jpeg;base64,'+pictures[id];$('photo').alt=title+' · '+caption
 $('plateTitle').textContent=title
 $('plateNote').textContent=caption
 $('plateNumber').textContent=String(showing+1).padStart(2,'0')+' / '+plates.length
 for(let [j,b] of [...$('plateList').children].entries())b.classList.toggle('current',j===showing)
 $('plateList').children[showing].scrollIntoView({block:'nearest',inline:'nearest'})
}
function openAlbum(key){
 if(!plates.length)return
 if(tour&&!paused)$('pause').click()
 hideSearch();album.showModal();displayPlate(Math.max(0,plates.findIndex(d=>d[1]===key)))
}
plates.forEach(([id,key,title,caption],i)=>{
 const b=el('button','');b.innerHTML='<small>'+String(i+1).padStart(2,'0')+'</small>'+esc(i===1?'行政楼 · 侧面':title)
 b.title=caption;b.onclick=()=>displayPlate(i);$('plateList').append(b)
})
$('showAlbum').hidden=!plates.length
$('showAlbum').onclick=()=>openAlbum(sel?.key)
$('closeAlbum').onclick=()=>album.close()
$('prevPlate').onclick=()=>displayPlate(showing-1)
$('nextPlate').onclick=()=>displayPlate(showing+1)
$('locate').onclick=()=>{
 let key=plates[showing][1],d=places.find(q=>q.key===key)
 album.close();closeAll()
 if(d){
  choose(d)
  if([51,52,53,55,56,57].includes(plates[showing][0]))$('entrance')?.click()
 }else zone(0)
}
album.onkeydown=e=>{if(e.key==='ArrowLeft')displayPlate(showing-1);if(e.key==='ArrowRight')displayPlate(showing+1)}
$('photo').onclick=()=>album.classList.toggle('wide')
album.onclose=()=>album.classList.remove('wide')
