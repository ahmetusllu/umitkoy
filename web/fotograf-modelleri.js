import * as THREE from './vendor/three.module.js';

// Approximate appearance assets. All dimensions are nominal preview units,
// not survey measurements. No Google photograph pixels enter these materials.
const cache=new Map();
const mat=(color,extra={})=>new THREE.MeshStandardMaterial({color,roughness:.82,...extra});
const wood=mat('#a67a49'), darkWood=mat('#6a4830'), cream=mat('#e8dfc4');
const glass=mat('#b2d5ce',{transparent:true,opacity:.16,metalness:.15,roughness:.2,depthWrite:false,side:THREE.DoubleSide});
const metal=mat('#424c47',{metalness:.3});

function texture(kind){
  if(cache.has(kind))return cache.get(kind);
  const c=document.createElement('canvas');c.width=c.height=512;
  const x=c.getContext('2d');
  if(kind==='wood'){
    x.fillStyle='#987144';x.fillRect(0,0,512,512);
    for(let i=0;i<100;i++){x.strokeStyle=`rgba(54,31,16,${.04+(i%5)*.018})`;x.lineWidth=1+i%3;x.beginPath();x.moveTo(i*5.23,0);x.bezierCurveTo(i*5.23+12,180,i*5.23-12,330,i*5.23,512);x.stroke();}
  }else if(kind==='floral'){
    x.fillStyle='#dcd3b3';x.fillRect(0,0,512,512);
    for(let i=0;i<14;i++){const a=(i*137)%512,b=(i*197)%512;x.save();x.translate(a,b);x.rotate(i*.9);x.strokeStyle='#747d4a';x.lineWidth=3;x.beginPath();x.moveTo(0,0);x.bezierCurveTo(0,30,40,35,30,90);x.stroke();for(let j=0;j<3;j++){x.fillStyle=j%2?'#7c8c55':'#596e44';x.beginPath();x.ellipse(j*12-9,22+j*14,9,20,.7,0,Math.PI*2);x.fill();}for(let j=0;j<6;j++){x.fillStyle=['#bd6e62','#b36a65','#d9a19a'][j%3];x.beginPath();x.ellipse(Math.cos(j)*13,Math.sin(j)*13,12,18,j,0,Math.PI*2);x.fill();}x.fillStyle='#8e5e45';x.beginPath();x.arc(0,0,7,0,7);x.fill();x.restore();}
  }else if(kind==='tiles'){
    x.fillStyle='#deddd1';x.fillRect(0,0,512,512);x.strokeStyle='#7e8279';x.lineWidth=2;x.strokeRect(1,1,510,510);
    for(const [cx,cy] of [[256,256],[0,0],[512,0],[0,512],[512,512]]){x.save();x.translate(cx,cy);x.strokeStyle='#72796f';for(let j=0;j<8;j++){x.save();x.rotate(j*Math.PI/4);x.beginPath();x.moveTo(0,0);x.bezierCurveTo(-65,-50,-82,-115,0,-150);x.bezierCurveTo(82,-115,65,-50,0,0);x.stroke();x.restore();}for(const r of [24,42,170,187]){x.beginPath();x.arc(0,0,r,0,7);x.stroke();}x.restore();}
  }else if(kind==='wicker'){
    x.fillStyle='#b99860';x.fillRect(0,0,512,512);for(let i=0;i<32;i++){x.strokeStyle=i%2?'#d3b37b':'#8d713d';x.lineWidth=4;x.beginPath();x.moveTo(i*18-50,0);x.lineTo(i*18+100,512);x.stroke();x.beginPath();x.moveTo(0,i*18);x.lineTo(512,i*18-120);x.stroke();}
  }
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;
  if(kind==='wood')t.repeat.set(2,2);if(kind==='tiles')t.repeat.set(6,5);if(kind==='wicker')t.repeat.set(2,2);
  cache.set(kind,t);return t;
}
function mesh(g,geometry,material,position,rotation){const o=new THREE.Mesh(geometry,material);if(position)o.position.set(...position);if(rotation)o.rotation.set(...rotation);o.castShadow=true;o.receiveShadow=true;g.add(o);return o;}
const box=(g,d,p,m=cream,r)=>mesh(g,new THREE.BoxGeometry(...d),m,p,r);
const cylinder=(g,rt,rb,h,p,m=wood,segments=24)=>mesh(g,new THREE.CylinderGeometry(rt,rb,h,segments),m,p);
function beam(g,a,b,r,m=wood){const aa=new THREE.Vector3(...a),bb=new THREE.Vector3(...b);const d=bb.clone().sub(aa);const o=cylinder(g,r,r,d.length(),aa.clone().add(bb).multiplyScalar(.5).toArray(),m,10);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());return o;}
function tag(g,category,source){g.userData={...g.userData,category,source_id:source,scale_status:'uncalibrated_photo_appearance',real_dimensions_m:null};return g;}
function component(parent,name,category,source){const g=new THREE.Group();g.name=name;tag(g,category,source);parent.add(g);return g;}
function torus(g,r,t,p,m=wood,rotation=[Math.PI/2,0,0]){return mesh(g,new THREE.TorusGeometry(r,t,6,40),m,p,rotation);}
function leafTree(g,x,z){
  const trunk=mat('#827454'),leaf=mat('#6e8051');
  const branches=[[[x,.4,z],[x-.1,2.6,z+.06],.13],[[x-.1,1.7,z],[x-.8,3.05,z+.13],.095],[[x-.1,1.75,z],[x+.75,3.15,z-.16],.10],[[x+.2,2.35,z],[x+.1,3.55,z+.05],.07]];
  for(const [a,b,r] of branches)beam(g,a,b,r,trunk);
  for(let i=0;i<35;i++){const angle=i*2.3999,r=.35+(i%5)*.13,y=2.8+(i%4)*.21;const o=mesh(g,new THREE.IcosahedronGeometry(.28+(i%3)*.06,0),leaf,[x+Math.cos(angle)*r,y,z+Math.sin(angle)*r*.65]);o.scale.set(1.5,.55,1);}
}
function woodArmchair(parent,x,z,rot=0){
  const g=new THREE.Group();parent.add(g);g.position.set(x,0,z);g.rotation.y=rot;
  const woven=mat('#c5a26c',{map:texture('wicker')}),cushion=mat('#e9dfc7');
  for(const sx of [-1,1])for(const sz of [-1,1])beam(g,[sx*.31,.03,sz*.3],[sx*.34,.67,sz*.27],.04);
  box(g,[.63,.12,.65],[0,.48,0],wood);box(g,[.56,.09,.6],[0,.58,0],cushion);
  const back=box(g,[.55,.82,.09],[0,.96,.29],woven,[-.16,0,0]);
  for(const sx of [-1,1]){beam(g,[sx*.29,.49,.28],[sx*.29,1.36,.39],.04);box(g,[.095,.07,.76],[sx*.38,.79,0],wood);beam(g,[sx*.38,.7,-.25],[sx*.31,.35,-.25],.03);}
  for(const sx of [-1,1])box(g,[.07,.58,.025],[sx*.26,.93,.20],cushion,[-.16,0,0]);
  return g;
}
function floralChair(parent,x,z,rotation=0){
  const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=rotation;parent.add(g);
  const floral=mat('#dbd0b4',{map:texture('floral')}),seat=mat('#65694b');
  for(const sx of [-1,1])for(const sz of [-1,1])beam(g,[sx*.23,.02,sz*.22],[sx*.25,.49,sz*.23],.027,cream);
  box(g,[.54,.11,.53],[0,.50,0],seat);
  for(const sx of [-1,1])beam(g,[sx*.25,.50,.23],[sx*.25,1.15,.27],.032,cream);
  const back=mesh(g,new THREE.SphereGeometry(1,24,12),floral,[0,.99,.27]);back.scale.set(.28,.30,.045);
  const frame=torus(g,.29,.025,[0,.99,.27],cream,[0,0,0]);frame.scale.set(1,1.08,1);
  return g;
}
function pendant(parent,x,y,z,r=.44){
  const g=new THREE.Group();g.position.set(x,y,z);parent.add(g);
  beam(g,[0,0,0],[0,.52,0],.012,metal);
  const woven=mat('#bb9559');
  for(let j=0;j<14;j++){
    const a=j*Math.PI/7,pts=[];
    for(let k=0;k<=12;k++){const f=k/12,rr=r*(.12+Math.sin(f*Math.PI*.82)*.88);pts.push(new THREE.Vector3(Math.cos(a)*rr,-f*.28,Math.sin(a)*rr));}
    mesh(g,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),12,.008,4,false),woven);
  }
  for(let j=1;j<=6;j++){const f=j/6,rr=r*(.12+Math.sin(f*Math.PI*.82)*.88);torus(g,rr,.008,[0,-f*.28,0],woven);}
  const bulb=mesh(g,new THREE.SphereGeometry(.055,10,8),mat('#ffe6ac',{emissive:'#ffb64e',emissiveIntensity:1.8}),[0,-.10,0]);
  return g;
}
function windowBay(g,x,width,height,z,frame=metal,door=false){
  const lower=door?.58:0;
  box(g,[width,height,.035],[x,height/2,z],glass);
  for(const xx of [x-width/2,x+width/2])box(g,[.055,height,.08],[xx,height/2,z],frame);
  for(const yy of [0,height])box(g,[width,.055,.08],[x,yy,z],frame);
  if(door){box(g,[width-.08,lower,.045],[x,lower/2,z+.012],cream);box(g,[.035,.28,.035],[x+width*.34,1.03,z+.065],metal);}
}
function textBoard(parent,text,x,y,z,width,height,color='#34362c',bg=null){
  const c=document.createElement('canvas');c.width=1024;c.height=256;const ctx=c.getContext('2d');
  if(bg){ctx.fillStyle=bg;ctx.fillRect(0,0,1024,256);}ctx.fillStyle=color;ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='italic bold 130px Georgia';ctx.fillText(text,512,128,1000);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;
  const board=mesh(parent,new THREE.PlaneGeometry(width,height),new THREE.MeshBasicMaterial({map:t,transparent:true,side:THREE.DoubleSide}),[x,y,z]);board.castShadow=false;return board;
}
function awning(g,x,y,z,width){
  const stripes=14,clothBlack=mat('#343b3b'),clothWhite=mat('#e9e5d9');
  for(let i=0;i<stripes;i++){const xx=x-width/2+(i+.5)*width/stripes;
    box(g,[width/stripes+.003,.045,.66],[xx,y-.11,z+.29],i%2?clothWhite:clothBlack,[.25,0,0]);
    box(g,[width/stripes+.003,.23,.045],[xx,y-.24,z+.61],i%2?clothWhite:clothBlack);
  }
  textBoard(g,'The Cups',x,y-.25,z+.64,width*.62,.20,'#f7f2e8');
}
function buildCups(root,source){
  root.userData.default_camera=[9,6,12];
  const facade=component(root,'cups_white_facade','cephe',source),front=1.15;
  // Openings remain real holes; no solid white plane behind the glazing.
  box(facade,[.65,5.0,.3],[-3.35,2.5,front],mat('#e8e2d0'));
  box(facade,[.70,5.0,.3],[-.25,2.5,front],mat('#e8e2d0'));
  box(facade,[.65,5.0,.3],[3.25,2.5,front],mat('#e8e2d0'));
  box(facade,[6.5,.4,.3],[0,2.7,front],mat('#e8e2d0'));
  box(facade,[6.5,.45,.3],[0,5.05,front],mat('#e8e2d0'));
  box(facade,[3.05,2.05,.3],[1.7,3.95,front],mat('#e8e2d0'));
  const openings=component(root,'cups_glazing_and_entry','giris',source);
  for(const [x,w,h,y] of [[-1.82,2.4,2.43,0],[-1.82,2.4,1.85,2.93],[1.55,2.55,2.43,0]]){
    const bay=new THREE.Group();bay.position.y=y;openings.add(bay);windowBay(bay,x,w,h,front+.20,metal,false);
    box(bay,[.055,h,.085],[x,h/2,front+.215],metal);box(bay,[w,.04,.08],[x,h*.61,front+.215],metal);
    if(x>0)box(bay,[.03,.27,.06],[x-.14,1.13,front+.27],metal);
  }
  // Visible right glass leaf is open. Exact door and sill dimensions are uncalibrated.
  const openLeaf=new THREE.Group();openLeaf.position.set(2.8,0,front+.22);openLeaf.rotation.y=-.45;openings.add(openLeaf);windowBay(openLeaf,-.62,1.24,2.43,0,metal,false);
  const terrace=component(root,'cups_raised_front_and_awning','teras',source);
  box(terrace,[7,.22,1.5],[0,-.11,front+.63],mat('#aaa99e'));box(terrace,[3.0,.11,.43],[1.6,-.275,front+1.15],mat('#9b9e91'));
  for(const [x,y,w] of [[-1.82,2.46,2.7],[1.56,2.46,2.8],[-1.82,4.85,2.65]])awning(terrace,x,y,front+.21,w);
  const decor=component(root,'cups_sign_and_planter','dekor',source);textBoard(decor,'The Cups',1.55,4.03,front+.20,2.55,.58);textBoard(decor,'Coffee House',1.55,3.62,front+.20,1.65,.27);
  box(decor,[2.8,.69,.36],[-1.87,.34,front+1.38],metal);
  const plants=mat('#879b4c');for(let i=0;i<12;i++){const o=mesh(decor,new THREE.IcosahedronGeometry(.28,0),plants,[-3.55+(i%4)*.15,.45+Math.floor(i/4)*.23,front+1.2+(i%2)*.12]);o.scale.y=1.5;}
  const lights=component(root,'cups_oval_wall_lights','aydinlatma',source);
  for(const [x,y] of [[-3.43,3.25],[-3.39,1.93],[-.35,3.0],[.24,3.0],[-.29,2.2],[.28,2.2]]){const o=mesh(lights,new THREE.SphereGeometry(1,12,8),metal,[x,y,front+.20]);o.scale.set(.055,.12,.032);}
}
function buildDeluna(root,source){
  root.userData.default_camera=[8.5,6.5,10.0];
  const floor=component(root,'deluna_patterned_floor','dekor',source);
  box(floor,[6.6,.10,5.5],[0,-.05,0],mat('#d7d4c6',{map:texture('tiles')}));
  const terrace=component(root,'deluna_glass_garden_room','teras',source);
  for(let i=0;i<5;i++)if(i!==1&&i!==2)windowBay(terrace,-2.65+i*1.33,1.31,2.8,-2.70,metal,false);
  for(const side of [-1,1])for(let i=0;i<4;i++){const bay=new THREE.Group();terrace.add(bay);bay.position.set(side*3.28,0,1.9-i*1.35);bay.rotation.y=Math.PI/2;windowBay(bay,0,1.33,2.8,0,metal);}
  for(let i=0;i<6;i++)box(terrace,[.055,.11,5.55],[-3.25+i*1.3,3.06,0],metal);
  box(terrace,[6.6,.13,.13],[0,3.05,-2.72],metal);
  // Roof panels omitted for the cutaway, while the visible beams remain.
  const entry=component(root,'deluna_visible_glass_partition_opening','giris',source);
  for(const i of [1,2])windowBay(entry,-2.65+i*1.33,1.31,2.8,-2.70,metal,true);
  entry.userData.note='İç-teras cam açıklığı. Sokaktaki müşteri ana girişi olduğu doğrulanmadı.';
  box(entry,[.04,2.55,.06],[-1.30,1.28,-2.64],metal);box(entry,[.04,.25,.04],[-1.12,1.15,-2.61],metal);
  const tree=component(root,'deluna_tree_ring_and_low_wood_surround','dekor',source);
  cylinder(tree,1.05,1.05,.54,[-.8,.27,.3],wood,50);
  cylinder(tree,.69,.69,.57,[-.8,.29,.3],mat('#544c2d'),40);
  torus(tree,.85,.20,[-.8,.55,.3],wood);
  torus(tree,.66,.025,[-.8,.56,.3],mat('#ffd55e',{emissive:'#ffd130',emissiveIntensity:1.8}));leafTree(tree,-.8,.3);
  const chairs=component(root,'deluna_woven_wood_armchairs','mobilya',source);
  woodArmchair(chairs,-2.0,1.65,-.18);woodArmchair(chairs,.2,1.7,.12);
  const round=component(root,'deluna_small_round_wood_table','mobilya',source);cylinder(round,.42,.42,.07,[-1.05,.53,1.98]);beam(round,[-1.05,.04,1.98],[-1.05,.5,1.98],.07);cylinder(round,.26,.32,.045,[-1.05,.045,1.98]);
  const seating=component(root,'deluna_upholstered_seating_zone','oturma',source);
  for(const [x,z,r] of [[1.65,-1.65,0],[2.55,-1.3,-1.2],[1.6,.18,2.9]]){const ch=new THREE.Group();ch.position.set(x,0,z);ch.rotation.y=r;seating.add(ch);for(const sx of [-1,1])for(const sz of [-1,1])beam(ch,[sx*.23,.02,sz*.23],[sx*.23,.47,sz*.23],.028,wood);box(ch,[.57,.12,.57],[0,.5,0],mat('#d9d0ba'));const back=mesh(ch,new THREE.SphereGeometry(1,18,10),mat('#d9d0ba'),[0,.78,.20]);back.scale.set(.32,.30,.11);}
  cylinder(seating,.53,.53,.045,[2.1,.69,-.7],mat('#e8e3d4'));cylinder(seating,.04,.04,.66,[2.1,.35,-.7],cream);
  const lights=component(root,'deluna_woven_amber_pendants','aydinlatma',source);
  for(const [x,z] of [[-2.2,.8],[2.35,.5],[-2.0,-1.8],[1.85,-2.0]])pendant(lights,x,2.64,z,.42);
}
function buildBikavanoz(root,source){
  root.userData.default_camera=[7,5,8.5];root.userData.temporal_status='historical_photo_listing_permanently_closed';
  const shell=component(root,'bikavanoz_glass_room_and_cream_beams','teras',source);
  box(shell,[6.1,.08,4.5],[0,-.04,0],mat('#766044',{map:texture('wood')}));
  for(let i=0;i<5;i++)windowBay(shell,-2.4+i*1.2,1.17,2.75,-2.2,cream);
  for(let i=0;i<3;i++){const bay=new THREE.Group();shell.add(bay);bay.position.set(3.0,0,-1.48+i*1.48);bay.rotation.y=Math.PI/2;windowBay(bay,0,1.45,2.75,0,cream);box(bay,[1.4,2.2,.015],[0,1.1,.015],mat('#cddbd5',{transparent:true,opacity:.55}));}
  for(let i=0;i<5;i++)box(shell,[.095,.12,4.5],[-3+i*1.5,2.86,0],cream);
  const seating=component(root,'bikavanoz_photo_seating_group','oturma',source);
  const tables=component(root,'bikavanoz_pedestal_tables','mobilya',source);
  for(const x of [-1.5,0,1.5]){box(tables,[1.46,.065,.88],[x,.77,-.25],mat('#b89764',{map:texture('wood')}));cylinder(tables,.07,.12,.68,[x,.37,-.25],cream);for(let i=0;i<4;i++){const a=i*Math.PI/2;beam(tables,[x,.11,-.25],[x+Math.cos(a)*.40,.04,-.25+Math.sin(a)*.40],.05,cream);}}
  const chairs=component(root,'bikavanoz_floral_cream_chairs','mobilya',source);
  chairs.userData.categories=['mobilya','oturma'];tables.userData.categories=['mobilya','oturma'];
  for(const x of [-2.10,-1.05,0,1.05,2.10]){floralChair(chairs,x,.55,Math.PI);floralChair(chairs,x,-1.05,0);}
  seating.userData.note='Fotoğraftaki masa-sandalye ilişkisi; toplam koltuk sayısı veya gerçek salon planı değildir.';
  const light=component(root,'bikavanoz_small_warm_beam_lights','aydinlatma',source);
  for(const x of [-2.2,-.75,.75,2.2])for(const z of [-1.5,.25,1.5]){const bulb=mesh(light,new THREE.ConeGeometry(.065,.14,12),mat('#fff4ce',{emissive:'#ffd79b',emissiveIntensity:1.2}),[x,2.71,z]);bulb.rotation.z=Math.PI;}
  const decor=component(root,'bikavanoz_table_runner_and_floral_detail','dekor',source);box(decor,[4.25,.008,.15],[0,.81,-.25],mat('#aaa36b'));
}
function buildBam(root,source){
  root.userData.default_camera=[3.8,3.0,5.5];
  const table=component(root,'bam_wood_table_surface','mobilya',source);
  box(table,[3.8,.10,2.65],[0,.7,0],mat('#997044',{map:texture('wood')}));
  table.userData.note='Fotoğrafta masa üstü var; görünmeyen ayaklar ve masanın tam boyutu oluşturulmadı.';
  const decor=component(root,'bam_wooden_letters_and_game_boxes','dekor',source);
  const shapes=[];
  const b=new THREE.Shape();b.moveTo(0,0);b.lineTo(0,.50);b.lineTo(.18,.50);b.bezierCurveTo(.40,.50,.40,.27,.22,.255);b.bezierCurveTo(.43,.25,.43,0,.18,0);b.closePath();
  for(const y of [.14,.37]){const hole=new THREE.Path();hole.absellipse(.16,y,.055,.055,0,Math.PI*2,true);b.holes.push(hole);}shapes.push(b);
  const a=new THREE.Shape();a.moveTo(0,0);a.lineTo(.15,.50);a.lineTo(.26,.50);a.lineTo(.42,0);a.lineTo(.30,0);a.lineTo(.26,.13);a.lineTo(.13,.13);a.lineTo(.10,0);a.closePath();const ah=new THREE.Path();ah.moveTo(.16,.22);ah.lineTo(.23,.22);ah.lineTo(.195,.36);ah.closePath();a.holes.push(ah);shapes.push(a);
  const m=new THREE.Shape();m.moveTo(0,0);m.lineTo(0,.50);m.lineTo(.12,.50);m.lineTo(.24,.25);m.lineTo(.36,.50);m.lineTo(.48,.50);m.lineTo(.48,0);m.lineTo(.37,0);m.lineTo(.37,.30);m.lineTo(.24,.08);m.lineTo(.11,.30);m.lineTo(.11,0);m.closePath();shapes.push(m);
  shapes.forEach((shape,i)=>mesh(decor,new THREE.ExtrudeGeometry(shape,{depth:.085,bevelEnabled:true,bevelSize:.009,bevelThickness:.009,bevelSegments:1,steps:1}),mat('#b39059',{map:texture('wood')}),[-.67+i*.48,.76,-.69]));
  for(const [x,h,col] of [[-1.22,.9,'#e9e1c9'],[-.25,1.23,'#226b78'],[.94,1.0,'#b8b16b']])box(decor,[.70,h,.13],[x,.75+h/2,-1.08],mat(col));
  decor.userData.note='Kutu siluetleri ve renkleri yaklaşık; ticari kutu/oyun kartı çizimleri doku olarak kopyalanmadı.';
  for(let i=0;i<7;i++)box(decor,[.28,.008,.40],[-.18+(i%2)*.34,.76,-.55+i*.28],mat(i%2?'#67919b':'#b3ac7e'));
  const drinks=component(root,'bam_glass_mugs','dekor',source);
  const drinkGlass=mat('#d3e3db',{transparent:true,opacity:.32,metalness:.1,roughness:.12});
  for(const [x,z,col,h,r] of [[-1.22,-.22,'#c1985c',.78,.15],[1.22,-.12,'#69251d',.57,.16]]){cylinder(drinks,r,r*.72,h,[x,.75+h/2,z],drinkGlass);cylinder(drinks,r*.92,r*.65,h*.84,[x,.75+h*.44,z],mat(col));const handle=torus(drinks,.14,.025,[x+r+.03,.75+h*.52,z],drinkGlass,[0,0,0]);handle.scale.y=1.2;}
}

export function buildPhotoModel(id,sourceId){
  const g=new THREE.Group();g.name=id+'_photo_appearance_uncalibrated';
  g.userData={source_id:sourceId,coordinate_role:'appearance_asset_not_map_geometry',metric_calibrated:false,unit_scale_to_metres:null,world_transform:null,interior_area_m2:null,layout_status:'visible_relations_only_illustrative_arrangement',textures:'original_procedural_materials_no_photo_pixels'};
  const build={cups:buildCups,deluna:buildDeluna,bikavanoz:buildBikavanoz,bam:buildBam}[id];if(!build)throw new Error('Unknown photo model '+id);build(g,sourceId);return g;
}

export function applyCategory(root,category){let visible=0;for(const child of root.children){child.visible=!!(category==='all'||child.userData.category===category||child.userData.categories?.includes(category));if(child.visible)visible++;}return visible;}
