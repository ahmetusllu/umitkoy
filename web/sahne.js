import * as THREE from './vendor/three.module.js';

const el = id => document.getElementById(id);
const host = el('canvas-host');
const viewport = host.parentElement;
let sceneData, candidates, renderer, scene, camera, designGroup, pilotMesh;
let mode='overview', plan=false, showDesign=true, progress=0, yaw=0;
let orbit={theta:0.40,phi:0.79,distance:125};
let drag=null, routePoints=[], routeLength=0;
const keys=new Set(), clock=new THREE.Timer();
const buildingPolys=[];
const statusText={candidate_inside_poi_entrance_unknown:'Daire içi adayı · giriş ve konum teyidi eksik',poi_outside_entrance_boundary_unresolved:'OSM noktası 61,2 m · sınırdaki giriş belirsiz',unresolved_address_only_historical_risk:'Yalnız adres · güncel faaliyet belirsiz',historical_google_maps_permanently_closed:'Google Maps: kalıcı olarak kapalı · tarihî fotoğraf modeli'};
function link(label,url){const a=document.createElement('a');a.textContent=label+' ↗';a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
function makeLinks(item,parent){if(item.photos_url)parent.append(link(item.photo_source_ids?.length?'Maps / Tekil fotoğraf':'Maps / Fotoğraflar',item.photos_url));if(item.street_view_url)parent.append(link('Street View ara',item.street_view_url));if(item.official_url)parent.append(link('İşletme kaynağı',item.official_url));}
function material(color,extra={}){return new THREE.MeshStandardMaterial({color,roughness:1,...extra});}
function polygonShape(poly){const s=new THREE.Shape(poly.outer.map(([x,y])=>new THREE.Vector2(x,y)));for(const ring of poly.holes||[])s.holes.push(new THREE.Path(ring.map(([x,y])=>new THREE.Vector2(x,y))));return s;}
function surface(poly,mat,height=0,depth=0){const sh=polygonShape(poly);const geometry=depth?new THREE.ExtrudeGeometry(sh,{depth,bevelEnabled:false}):new THREE.ShapeGeometry(sh);geometry.rotateX(-Math.PI/2);const mesh=new THREE.Mesh(geometry,mat);mesh.position.y=height;mesh.receiveShadow=true;mesh.castShadow=depth>0;return mesh;}
function line(points,color,dashed=false,y=0.035){const geometry=new THREE.BufferGeometry().setFromPoints(points.map(([x,n])=>new THREE.Vector3(x,y,-n)));const mat=dashed?new THREE.LineDashedMaterial({color,dashSize:0.7,gapSize:0.55}):new THREE.LineBasicMaterial({color});const obj=new THREE.Line(geometry,mat);obj.computeLineDistances();return obj;}
function insideRing(x,z,ring){let result=false;const y=-z;for(let i=0,j=ring.length-1;i<ring.length;j=i++){const a=ring[i],b=ring[j];if(((a[1]>y)!==(b[1]>y))&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])result=!result;}return result;}
function segmentDistance(x,y,a,b){const dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy;const t=l?Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/l)):0;return Math.hypot(x-a[0]-t*dx,y-a[1]-t*dy);}
function collision(position){if(Math.hypot(position.x,position.z)>49.7)return true;for(const poly of buildingPolys){if(insideRing(position.x,position.z,poly.outer))return true;for(let i=1;i<poly.outer.length;i++)if(segmentDistance(position.x,-position.z,poly.outer[i-1],poly.outer[i])<.3)return true;}return false;}
function routeAt(distance){let rest=distance;for(let i=1;i<routePoints.length;i++){const length=routePoints[i].distanceTo(routePoints[i-1]);if(rest<=length)return routePoints[i-1].clone().lerp(routePoints[i],length?rest/length:0);rest-=length;}return routePoints.at(-1)?.clone()||new THREE.Vector3();}
function setOverview(){mode='overview';viewport.classList.remove('walk-mode');el('walk-hud').hidden=true;keys.clear();yaw=0;}
function setPlan(value){plan=value;if(value)setOverview();viewport.classList.toggle('plan-mode',value);el('plan').hidden=!value;host.hidden=value;for(const [id,active] of [['viewplan',value],['view3d',!value]]){el(id).classList.toggle('active',active);el(id).setAttribute('aria-selected',String(active));}}
function startWalk(){if(!showDesign||!routePoints.length)return;setPlan(false);mode='walk';progress=0;yaw=0;viewport.classList.add('walk-mode');el('walk-hud').hidden=false;el('walk-end').hidden=true;updateCamera(0);}
function updateCamera(dt){if(mode==='overview'){camera.position.set(orbit.distance*Math.sin(orbit.phi)*Math.sin(orbit.theta),orbit.distance*Math.cos(orbit.phi),orbit.distance*Math.sin(orbit.phi)*Math.cos(orbit.theta));camera.lookAt(0,0,0);}else{let delta=0;if(keys.has('KeyW')||keys.has('ArrowUp'))delta+=1.4*dt;if(keys.has('KeyS')||keys.has('ArrowDown'))delta-=1.4*dt;if(keys.has('KeyA')||keys.has('ArrowLeft'))yaw+=dt;if(keys.has('KeyD')||keys.has('ArrowRight'))yaw-=dt;const next=Math.max(0,Math.min(routeLength,progress+delta));const pos=routeAt(next);if(!collision(pos))progress=next;camera.position.copy(routeAt(progress));const ahead=routeAt(Math.min(routeLength,progress+.2));if(ahead.distanceTo(camera.position)<.01)ahead.copy(camera.position).add(routePoints.at(-1).clone().sub(routePoints[0]).normalize());const dir=ahead.sub(camera.position);dir.applyAxisAngle(new THREE.Vector3(0,1,0),yaw);camera.lookAt(camera.position.clone().add(dir));el('walk-progress').textContent=`${progress.toFixed(1).replace('.',',')} / ${routeLength.toFixed(1).replace('.',',')} m`;el('progress-fill').style.width=`${100*progress/routeLength}%`;el('walk-end').hidden=progress<routeLength-.05;}}
function resize(){if(!renderer)return;const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();}
function draw(){requestAnimationFrame(draw);clock.update();const dt=Math.min(clock.getDelta(),.05);if(!renderer||plan)return;updateCamera(dt);renderer.render(scene,camera);const heading=camera.getWorldDirection(new THREE.Vector3());const dx=-heading.x,dy=heading.z;document.querySelector('.compass span').style.transform=`rotate(${Math.atan2(dy,dx)+Math.PI/2}rad)`;if(pilotMesh){const p=pilotMesh.position.clone().add(new THREE.Vector3(0,3,0)).project(camera);const label=el('callout');label.style.left=`${Math.max(10,Math.min(host.clientWidth-245,(p.x*.5+.5)*host.clientWidth-95))}px`;label.style.top=`${Math.max(190,Math.min(host.clientHeight-155,(-p.y*.5+.5)*host.clientHeight-68))}px`;label.style.visibility=mode==='walk'||p.z>1?'hidden':'visible';}}

async function init(){
  const response=await fetch('./veri.json');if(!response.ok)throw new Error('Sahne verisi okunamadı');
  const data=await response.json();sceneData=data.scene;candidates=data.candidates;
  const bam=candidates.find(c=>c.id==='bam');if(bam)makeLinks(bam,el('pilot-links'));
  for(const item of candidates.filter(c=>c.id!=='bam'&&!c.alias_of)){
    const card=document.createElement('div');card.className='candidate';const b=document.createElement('b');b.textContent=item.name;const small=document.createElement('small');small.textContent=statusText[item.membership_status]||item.membership_status;card.append(b,small);const links=document.createElement('div');links.className='links';makeLinks(item,links);card.append(links);el('candidates').append(card);
  }
  renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.75));renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.35;host.append(renderer.domElement);
  scene=new THREE.Scene();scene.background=new THREE.Color('#e5e8dc');scene.fog=new THREE.Fog('#e5e8dc',110,210);
  camera=new THREE.PerspectiveCamera(43,1,.1,400);
  const hemi=new THREE.HemisphereLight('#fff9e6','#8a9c83',2.8);scene.add(hemi);
  const sun=new THREE.DirectionalLight('#fff5da',3);sun.position.set(-45,65,35);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-65;sun.shadow.camera.right=65;sun.shadow.camera.top=65;sun.shadow.camera.bottom=-65;sun.shadow.camera.far=180;sun.shadow.bias=-.0005;sun.shadow.normalBias=.03;scene.add(sun);
  const base=new THREE.Mesh(new THREE.CircleGeometry(50,180),material('#dce0ce'));base.rotation.x=-Math.PI/2;base.receiveShadow=true;scene.add(base);
  designGroup=new THREE.Group();scene.add(designGroup);
  for(const area of sceneData.green_areas||[])for(const poly of area.polygons_xy)scene.add(surface(poly,material('#a6bb86'),.012));
  const roadMat=material('#a8b6a8');const sidewalkMat=material('#d8bd85');
  for(const item of sceneData.design_surfaces)for(const poly of item.polygons_xy){designGroup.add(surface(poly,item.id==='design-road'?roadMat:sidewalkMat,item.id==='design-road'?.018:0,item.id==='design-sidewalk'?.15:0));}
  for(const building of sceneData.buildings){const pilot=sceneData.pilot_cafe.possible_building_ids.includes(building.id);for(const poly of building.polygons_xy){buildingPolys.push(poly);scene.add(surface(poly,material(pilot?'#afc5af':'#c3c6b8'),.025));scene.add(line(poly.outer,'#7b8c7b',false,.06));const block=surface(poly,material(pilot?'#90b19d':'#c8c7b7'),0,building.preview_height_m);designGroup.add(block);const edges=new THREE.LineSegments(new THREE.EdgesGeometry(block.geometry,25),new THREE.LineBasicMaterial({color:pilot?'#618772':'#a2a995',transparent:true,opacity:.5}));designGroup.add(edges);}}
  for(const road of sceneData.roads){const g=road.geometry_xy;const lines=g.type==='LineString'?[g.coordinates]:g.coordinates;for(const points of lines)scene.add(line(points,'#50745e',true,.04));}
  scene.add(line(sceneData.boundary.polygon_xy,'#709577',true,.07));
  const center=new THREE.Mesh(new THREE.RingGeometry(.3,.38,24),new THREE.MeshBasicMaterial({color:'#5f7e64',side:THREE.DoubleSide}));center.rotation.x=-Math.PI/2;center.position.y=.04;scene.add(center);
  const pilotPosition=sceneData.cafes[0].position;pilotMesh=new THREE.Mesh(new THREE.CylinderGeometry(.42,.42,2.5,16),material('#356f58'));pilotMesh.position.set(pilotPosition[0],7.5,pilotPosition[2]);scene.add(pilotMesh);const dot=new THREE.Mesh(new THREE.SphereGeometry(.7,20,12),material('#356f58'));dot.position.copy(pilotMesh.position).add(new THREE.Vector3(0,1.5,0));scene.add(dot);
  const preview=sceneData.route.technical_preview;routePoints=preview.waypoints.map(p=>new THREE.Vector3(...p));for(let i=1;i<routePoints.length;i++)routeLength+=routePoints[i].distanceTo(routePoints[i-1]);
  if(routePoints.length){const linePoints=routePoints.map(v=>new THREE.Vector3(v.x,.19,v.z));const g=new THREE.BufferGeometry().setFromPoints(linePoints);const routeLine=new THREE.Line(g,new THREE.LineDashedMaterial({color:'#b87529',dashSize:.5,gapSize:.45}));routeLine.computeLineDistances();designGroup.add(routeLine);}else el('walk').disabled=true;
  // D04: soft fog rings provide the designed circular scene ending; no fake real-world objects.
  for(let i=0;i<8;i++){const fog=new THREE.Mesh(new THREE.RingGeometry(48+i*.23,50.1,180),new THREE.MeshBasicMaterial({color:'#e5e8dc',transparent:true,opacity:.08,depthWrite:false,side:THREE.DoubleSide}));fog.rotation.x=-Math.PI/2;fog.position.y=.20+i*.02;designGroup.add(fog);}
  resize();el('loading').hidden=true;
  window.__atlas={ready:true,renderer,scene,camera,sceneData,startWalk,setOverview,setPlan,collision,routeAt,getState:()=>({mode,plan,showDesign,progress,routeLength,camera:camera.position.toArray()}),setProgress(value){progress=Math.max(0,Math.min(routeLength,value));updateCamera(0);},getRenderInfo:()=>({calls:renderer.info.render.calls,triangles:renderer.info.render.triangles})};
  draw();
}
el('view3d').onclick=()=>{setPlan(false);resize();};el('viewplan').onclick=()=>setPlan(true);
el('design').onchange=e=>{showDesign=e.target.checked;designGroup.visible=showDesign;el('assumption').textContent=showDesign?'Önizleme varsayımları: yol 6 m · kaldırım 1,5 m · kütle yüksekliği 6 m · düz zemin':'Yalnız OSM izleri. Kaldırım, yükseklik ve kot ölçüleri henüz yok.';el('walk').disabled=!showDesign||!routePoints.length;if(!showDesign)setOverview();};
el('reset').onclick=()=>{setPlan(false);setOverview();orbit={theta:.40,phi:.79,distance:125};resize();};el('walk').onclick=startWalk;el('walk-exit').onclick=setOverview;
host.addEventListener('pointerdown',e=>{host.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY};});
host.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(mode==='overview'){orbit.theta-=dx*.007;orbit.phi=Math.max(.15,Math.min(1.4,orbit.phi+dy*.006));}else yaw-=dx*.007;drag={x:e.clientX,y:e.clientY};});
host.addEventListener('pointerup',()=>drag=null);host.addEventListener('pointercancel',()=>drag=null);
host.addEventListener('wheel',e=>{if(mode!=='overview')return;e.preventDefault();orbit.distance=Math.max(40,Math.min(190,orbit.distance+e.deltaY*.06));},{passive:false});
window.addEventListener('keydown',e=>{if(mode==='walk'&&['KeyW','KeyS','KeyA','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();keys.add(e.code);}if(e.code==='Escape')setOverview();});window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',()=>keys.clear());new ResizeObserver(resize).observe(host);
init().catch(error=>{el('loading').classList.add('error');el('loading').textContent=`3D sahne açılamadı: ${error.message}. Üstten planı veya bolge_plani.svg dosyasını açabilirsiniz.`;el('walk').disabled=true;console.error(error);});
