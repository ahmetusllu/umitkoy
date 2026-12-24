import * as THREE from './vendor/three.module.js';
import {GLTFExporter} from './vendor/GLTFExporter.js';
import {buildPhotoModel,applyCategory} from './fotograf-modelleri.js';

const el=id=>document.getElementById(id),host=el('model-canvas');
let catalog,current,root,renderer,scene,camera;
let selected='all',drag=null,target=new THREE.Vector3(0,1.15,0),orbit={theta:.6,phi:1.03,distance:12};
const models=new Map();
const statusLabels={observed:'Fotoğrafta görüldü',partial:'Kısmen görüldü',not_visible:'Fotoğrafta görünmüyor'};

function fit(){const w=host.clientWidth,h=host.clientHeight;if(!w||!h||!renderer)return;renderer.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();}
function reset(){const bbox=new THREE.Box3().setFromObject(root),size=bbox.getSize(new THREE.Vector3());bbox.getCenter(target);target.y=Math.max(.8,target.y);const cam=root.userData.default_camera||[8,5,8];const v=new THREE.Vector3(...cam).sub(target);orbit={theta:Math.atan2(v.x,v.z),phi:Math.acos(v.y/v.length()),distance:Math.max(size.length()*1.23,5)};}
function category(value){selected=value;const details=current.categories[value];applyCategory(root,value);el('unseen').hidden=value==='all'||!!details?.modelled;el('model-caption').textContent=value==='all'?current.summary:details?.description||'';for(const button of document.querySelectorAll('.category'))button.classList.toggle('active',button.dataset.category===value);}
function selectCafe(ident){
  current=catalog.cafes.find(c=>c.id===ident);if(!current)throw new Error('Kafe bulunamadı');
  if(root)scene.remove(root);if(!models.has(ident))models.set(ident,buildPhotoModel(ident,current.source.id));root=models.get(ident);root.userData.source=current.source;scene.add(root);
  el('summary').textContent=current.summary;el('model-title').textContent=current.name;el('business-note').textContent=current.id==='bikavanoz'?current.business_status:'';
  el('source-photo').src='../'+current.source.local_reference;el('photo-link').href=current.source.photo_url;el('source-open').href=current.source.photo_url;
  el('photo-author').textContent=current.source.uploader;
  const date=current.source.photo_label_date;el('photo-date').textContent=`Fotoğraf başlığı: ${date} · Çekim etiketi: ${current.source.capture_date_label}`;
  el('photo-provenance').textContent=(current.source.uploader_type==='customer'?'Müşteri yüklemesi':'İşletme hesabı yüklemesi')+' · Google Maps · tek fotoğraf';
  el('categories').replaceChildren();
  for(const [key,label] of Object.entries(catalog.categories)){
    const details=current.categories[key],button=document.createElement('button');button.className='category '+(details.status==='not_visible'?'missing':details.status);button.dataset.category=key;
    const title=document.createElement('span');title.textContent=label;const subtitle=document.createElement('small');subtitle.textContent=statusLabels[details.status];button.append(title,subtitle);button.onclick=()=>category(key);el('categories').append(button);
  }
  el('missing').replaceChildren();for(const text of current.missing){const li=document.createElement('li');li.textContent=text;el('missing').append(li);}
  category('all');reset();
  const url=new URL(location.href);url.searchParams.set('cafe',ident);history.replaceState(null,'',url);
}
async function exportCurrent(){
  // Export all observed components. Never include reference photographs or map transforms.
  const old=selected;applyCategory(root,'all');
  const result=await new GLTFExporter().parseAsync(root,{binary:true,onlyVisible:true,trs:false});
  applyCategory(root,old);
  return result;
}
async function init(){
  const response=await fetch('./modeller.json');if(!response.ok)throw new Error('Model kataloğu okunamadı');catalog=await response.json();
  for(const item of catalog.cafes){const option=document.createElement('option');option.value=item.id;option.textContent=item.name;el('cafe').append(option);}
  renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;host.append(renderer.domElement);
  scene=new THREE.Scene();scene.background=new THREE.Color('#e4e7dc');camera=new THREE.PerspectiveCamera(42,1,.05,150);
  scene.add(new THREE.HemisphereLight('#fff6e6','#7f967b',2.5));const sun=new THREE.DirectionalLight('#fff3d3',2.5);sun.position.set(-5,9,8);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-7;sun.shadow.camera.right=7;sun.shadow.camera.top=7;sun.shadow.camera.bottom=-7;sun.shadow.camera.far=25;sun.shadow.normalBias=.02;scene.add(sun);
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.MeshStandardMaterial({color:'#e4e7dc',roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.45;floor.receiveShadow=true;scene.add(floor);
  const initial=new URL(location.href).searchParams.get('cafe');el('cafe').value=catalog.cafes.some(c=>c.id===initial)?initial:catalog.cafes[0].id;selectCafe(el('cafe').value);fit();el('loading').hidden=true;
  window.__photoModels={ready:true,catalog,renderer,scene,camera,selectCafe,category,exportCurrent,getRoot:()=>root,getState:()=>({cafe:current.id,category:selected,metric_calibrated:false,world_transform:null}),getMeshes:()=>{let count=0;root.traverseVisible(o=>{if(o.isMesh)count++;});return count;},getInfo:()=>({calls:renderer.info.render.calls,triangles:renderer.info.render.triangles})};
  function render(){requestAnimationFrame(render);camera.position.set(target.x+orbit.distance*Math.sin(orbit.phi)*Math.sin(orbit.theta),target.y+orbit.distance*Math.cos(orbit.phi),target.z+orbit.distance*Math.sin(orbit.phi)*Math.cos(orbit.theta));camera.lookAt(target);renderer.render(scene,camera);}render();
}
el('cafe').onchange=e=>selectCafe(e.target.value);el('all').onclick=()=>category('all');el('reset').onclick=reset;
el('download').onclick=async()=>{const button=el('download');button.disabled=true;try{const result=await exportCurrent();const url=URL.createObjectURL(new Blob([result],{type:'model/gltf-binary'}));const a=document.createElement('a');a.href=url;a.download=current.id+'_gorsel_olceksiz.glb';a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);}catch(error){button.textContent='Dışa aktarma başarısız: '+error.message;}finally{button.disabled=false;}};
host.addEventListener('pointerdown',e=>{host.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY};});host.addEventListener('pointermove',e=>{if(!drag)return;orbit.theta-=(e.clientX-drag.x)*.008;orbit.phi=Math.max(.28,Math.min(1.47,orbit.phi+(e.clientY-drag.y)*.006));drag={x:e.clientX,y:e.clientY};});host.addEventListener('pointerup',()=>drag=null);host.addEventListener('pointercancel',()=>drag=null);host.addEventListener('wheel',e=>{e.preventDefault();orbit.distance=Math.max(3,Math.min(28,orbit.distance+e.deltaY*.012));},{passive:false});new ResizeObserver(fit).observe(host);
init().catch(error=>{el('loading').textContent='Model açılamadı: '+error.message;console.error(error);});
