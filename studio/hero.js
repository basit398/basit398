// The hero: a CC0 VRoid model, posed with small IK helpers. Axes: +x hero's left, +y up, +z the way they face.
import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {VRMLoaderPlugin,VRMUtils} from '@pixiv/three-vrm';
export {T};export const V=(x,y,z)=>new T.Vector3(x,y,z),INK=0x1c1220,STR=[0xd455ab,0x7a4fe0,0xf2a227];
export const S=new T.Scene(),key=new T.DirectionalLight(0xffffff,Math.PI);S.add(key,key.target);key.position.set(-1.2,2.2,2.4);
const F=T.MathUtils,E=(x,y,z)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'YXZ')),flip=q=>new T.Quaternion(-q.x,q.y,-q.z,q.w);
let v,H,raw;const canv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),c);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t};
const ramp=new T.DataTexture(new Uint8Array([150,150,150,255,255,255,255,255]),2,1);ramp.minFilter=ramp.magFilter=T.NearestFilter;ramp.needsUpdate=true;
export const toon=(c,o={})=>new T.MeshToonMaterial({color:c,gradientMap:ramp,...o});const ink=new T.MeshBasicMaterial({color:INK,side:T.BackSide});
export async function load(){
 const ld=new GLTFLoader();ld.register(p=>new VRMLoaderPlugin(p));v=(await ld.loadAsync('/m/HairSample_Male.vrm')).userData.vrm;VRMUtils.rotateVRM0(v);S.add(v.scene);H=v.humanoid;raw=n=>H.getRawBoneNode(n);
 v.scene.traverse(o=>o.frustumCulled=false);
 const seen=new Set;v.scene.traverse(o=>{for(const m of [].concat(o.material||[])){if(seen.has(m))continue;seen.add(m);if(!m.isMToonMaterial)continue;
  if(m.isOutline){m.outlineWidthFactor=/HAIR|CLOTH/.test(m.name)?.0045:.003;m.outlineColorFactor.set(INK);m.outlineLightingMixFactor=0}
  m.shadingToonyFactor=.96;m.shadingShiftFactor=-.08;
  if(/SKIN/.test(m.name)){m.color.set(0xf0c39c);m.shadeColorFactor.set(0xc98463)}
  if(/HAIR/.test(m.name)){m.color.set(0xb9a6d8);m.shadeColorFactor.set(0x5d4a86)}
  if(/Iris/.test(m.name))tint(m,(r,g,b)=>{const l=(r+g+b)/3;return[l*1.25,l*.72,l*.42]});
  if(/Tops/.test(m.name)){m.shadeColorFactor.set(0x9b86ad)}
  if(/Bottoms/.test(m.name)){m.color.set(0x8f9bd0);m.shadeColorFactor.set(0x4a5088)}}});
 window.V0=v;extras();skinfix();cuffs();print();return v}
function skinfix(){v.scene.traverse(o=>{const m=[].concat(o.material||[])[0];if(!m||!/Body_00_SKIN/.test(m.name))return;const g=o.geometry,p=g.attributes.position,i=g.index,a=Array.from(i.array);const hid=k=>Math.abs(p.getX(k))<.5&&p.getY(k)>.5&&p.getY(k)<1.4-(.0)&&!(Math.abs(p.getX(k))<.07&&p.getY(k)>1.36);for(let k=0;k<a.length;k+=3)if(hid(a[k])&&hid(a[k+1])&&hid(a[k+2]))a[k]=a[k+1]=a[k+2]=0;g.setIndex(a)})}
function cuffs(){v.scene.traverse(o=>{if(!o.isSkinnedMesh||![].concat(o.material).some(m=>/Tops/.test(m.name)))return;const B=o.skeleton.bones,id=n=>B.indexOf(raw(n)),map={};for(const s of['left','right']){const lo=id(s+'LowerArm');raw(s+'Hand').traverse(b=>{const k=B.indexOf(b);if(k>=0)map[k]=lo})}const a=o.geometry.attributes.skinIndex.clone();o.geometry.setAttribute('skinIndex',a);for(let i=0;i<a.count;i++)for(let k=0;k<4;k++){const q=a.getComponent(i,k);if(q in map)a.setComponent(i,k,map[q])}a.needsUpdate=true})}
// expressions straight from the model's own face shapes, so brows, eyes and mouth mix freely
const FCL='ALL_Fun ALL_Sorrow ALL_Angry ALL_Joy ALL_Surprised BRW_Fun BRW_Sorrow BRW_Angry BRW_Joy BRW_Surprised EYE_Close EYE_Close_R EYE_Close_L EYE_Joy EYE_Joy_R EYE_Joy_L EYE_Angry EYE_Sorrow EYE_Surprised MTH_Natural MTH_Close MTH_Up MTH_Down MTH_A MTH_I MTH_U MTH_E MTH_O MTH_Angry MTH_Fun MTH_Joy MTH_Sorrow MTH_Surprised'.split(' ');
export function morph(o){v.scene.traverse(q=>{const I=q.morphTargetInfluences;if(I)FCL.forEach((k,i)=>I[i]=o[k]||0)})}
export function glow(c){v.scene.traverse(o=>{for(const m of[].concat(o.material||[]))if(m.isMToonMaterial&&/Iris/.test(m.name)){m.emissive.set(c||0);m.emissiveIntensity=c?1:0}})}
function print(){v.scene.updateMatrixWorld(true);let me,mt;v.scene.traverse(o=>{for(const m of [].concat(o.material||[]))if(!m.isOutline&&/Tops/.test(m.name)){me=o;mt=m}});const rc=new T.Raycaster,uv=(x,y)=>{rc.set(V(x,y,1),V(0,0,-1));const q=rc.intersectObject(me).find(h=>1);return q&&q.uv};
 const c=uv(0,1.2),r=uv(.08,1.2),u=uv(0,1.26);L('uv',me.name,c?.toArray(),r?.toArray(),u?.toArray());if(!c||!r||!u)return;const i=mt.map.image,fl=mt.map.flipY,t=canv(i.width,i.height,(g)=>{g.drawImage(i,0,0);const w=i.width,h=i.height,Y=q=>fl?1-q:q;g.setTransform((r.x-c.x)*w/80,(Y(r.y)-Y(c.y))*h/80,-(u.x-c.x)*w/60,-(Y(u.y)-Y(c.y))*h/60,c.x*w,Y(c.y)*h);g.strokeStyle='#d8322a';g.lineWidth=15;g.lineCap='round';g.lineJoin='round';for(const d of['M-38 -26L-68 0L-38 26','M38 -26L68 0L38 26','M13 -36L-13 36'])g.stroke(new Path2D(d))});t.flipY=fl;mt.map=t;mt.shadeMultiplyTexture=t;mt.needsUpdate=true}
const L=(...a)=>window.L(...a);
function tint(m,f){const i=m.map.image,t=canv(i.width,i.height,(g,c)=>{g.drawImage(i,0,0);const d=g.getImageData(0,0,c.width,c.height),a=d.data;for(let k=0;k<a.length;k+=4){const q=f(a[k],a[k+1],a[k+2]);a[k]=q[0];a[k+1]=q[1];a[k+2]=q[2]}g.putImageData(d,0,0)});t.flipY=m.map.flipY;m.map=t;if(m.shadeMultiplyTexture)m.shadeMultiplyTexture=t;m.needsUpdate=true}
// ---- extras: headband with tails, cape, rope arms, fruit
const tmp=new T.Group;tmp.name='tmp';S.add(tmp);export const clear=()=>{tmp.traverse(o=>o.geometry?.dispose());tmp.clear()};
let band;function extras(){const h=raw('head');h.updateWorldMatrix(true,false);band=new T.Group;S.add(band)}
const strip=(pts,wid,mat,n=0)=>{const g=new T.BufferGeometry,p=[],ix=[];pts.forEach(([a,b],i)=>{p.push(...a.toArray(),...b.toArray());if(i){const k=i*2;ix.push(k-2,k-1,k,k-1,k+1,k)}});g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return new T.Mesh(g,mat)};
export function ribbon(t,wind){ // headband + two tails, rebuilt each frame in head space
 const h=raw('head'),m=h.matrixWorld,W=(x,y,z)=>V(-x,y,-z).applyMatrix4(m);const red=toon(0xd8322a,{side:T.DoubleSide}),edge=new T.MeshBasicMaterial({color:INK,side:T.DoubleSide});
 const ring=(r,h0,h1,mat)=>{const q=[];for(let i=0;i<=48;i++){const a=i/48*2*Math.PI,s=Math.sin(a),c=Math.cos(a),y=.018*c;q.push([W(s*(.118+r),BY+h0+y,BZ+c*(.136+r)),W(s*(.114+r),BY+h1+y,BZ+c*(.131+r))])}return strip(q,0,mat)};
 tmp.add(ring(0,-.004,.034,edge),ring(.002,0,.030,red));
 for(const s of[0,1]){const q=[],e=[];for(let i=0;i<=16;i++){const u=i/16,L=.34-.06*s,a=t*4*Math.PI+s*1.3-u*4.5,c=W(0,0,0),b=W(.02-.04*s,BY+.012,BZ-.14);const p=b.clone().add(wind.clone().multiplyScalar(u*L)).add(V(.03*Math.sin(a)*u,.045*Math.sin(a+.6)*u-.05*u*u,0)),wd=.017+.012*u;q.push([p.clone().add(V(0,wd,0)),p.clone().add(V(0,-wd*(i==16?.2:1),0))]);e.push([p.clone().add(V(0,wd+.005,0)),p.clone().add(V(0,-wd-.005,0))])}
  tmp.add(strip(e,0,edge).translateZ(-.003),strip(q,0,red))}}
export let BY=.115,BZ=.012;export const setBand=(y,z)=>{BY=y;BZ=z};
export function cape(t,wind,amp=1){ // draped from the shoulders, blown by the wind
 const L=raw('leftUpperArm').getWorldPosition(V()),R=raw('rightUpperArm').getWorldPosition(V()),N=raw('neck').getWorldPosition(V()),up=V(0,1,0),out=toon(0x24407e,{side:T.DoubleSide}),gold=toon(0xf2b632,{side:T.DoubleSide}),edge=new T.MeshBasicMaterial({color:INK,side:T.DoubleSide});
 const back=V().crossVectors(L.clone().sub(R),up).normalize().negate();if(back.dot(wind)<-.99)back.negate();const side=Math.min(1,Math.abs(wind.x)/(wind.length()+.01)),nx=24,ny=22,P=(i,j)=>{const u=i/nx*2-1,w=j/ny,a=u*1.25;const s=R.clone().lerp(L,(Math.sin(a)/Math.sin(1.25)*1.12+1)/2);s.y=N.y+.01-.075*Math.abs(u)**1.6;s.addScaledVector(back,.085*Math.cos(a)+.03);
  const f=Math.sin(t*2*Math.PI-w*5+u*2.4)*.05*w*amp+Math.sin(t*4*Math.PI-w*8-u*4)*.02*w*amp;return s.addScaledVector(L.clone().sub(R),u*w*.42*(1-side)).add(V(0,-Math.sign(wind.x)*u*w*.55*side,0)).add(V(0,-w*.82,0)).addScaledVector(wind,w*w*.62+f*2).add(V(f,Math.abs(f)*1.4+w*w*.22*wind.length(),0))};
 const mk=(j0,j1,mat,o=0)=>{const g=new T.BufferGeometry,p=[],ix=[];for(let j=j0;j<=j1;j++)for(let i=0;i<=nx;i++)p.push(...P(i,j).toArray());for(let j=0;j<j1-j0;j++)for(let i=0;i<nx;i++){const k=j*(nx+1)+i;ix.push(k,k+nx+1,k+1,k+1,k+nx+1,k+nx+2)}g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return new T.Mesh(g,mat)};
 tmp.add(mk(0,ny-2,out),mk(ny-2,ny,gold));
 const rim=[];for(let j=0;j<=ny;j++)rim.push(P(0,j));for(let i=0;i<=nx;i++)rim.push(P(i,ny));for(let j=ny;j>=0;j--)rim.push(P(nx,j));tmp.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(rim),160,.0045,5),edge))}
// a tube through a list of points, with an ink hull
export function tube(C,rad,c,closed=false,sg=10){const n=C.length-1,R=i=>typeof rad=='function'?rad(i/n):rad,fr=[];let N=null;
 for(let i=0;i<=n;i++){const t=(closed?C[(i+1)%n]:C[Math.min(n,i+1)]).clone().sub(closed?C[(i-1+n)%n]:C[Math.max(0,i-1)]).normalize();N=N||(Math.abs(t.y)>.9?V(1,0,0):V(0,1,0));N=N.clone().addScaledVector(t,-N.dot(t)).normalize();fr.push([N,t.clone().cross(N)])}
 const mk=(o,mat)=>{const p=[],ix=[];for(let i=0;i<=n;i++)for(let j=0;j<=sg;j++){const q=j/sg*2*Math.PI,r=R(i)+o;p.push(...C[i].clone().addScaledVector(fr[i][0],Math.cos(q)*r).addScaledVector(fr[i][1],Math.sin(q)*r).toArray())}
  for(let i=0;i<n;i++)for(let j=0;j<sg;j++){const k=i*(sg+1)+j;ix.push(k,k+sg+1,k+1,k+1,k+sg+1,k+sg+2)}const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix.reverse());g.computeVertexNormals();return new T.Mesh(g,mat)};
 tmp.add(mk(0,toon(c,{side:T.DoubleSide})),mk(.0055,ink))}
// three strands plaited along a curve
export function braid(pts,r,{tw=5,ph=0,closed=false,n=150,cols=STR}={}){const cv=new T.CatmullRomCurve3(pts,closed),f=cv.computeFrenetFrames(n,closed),R=u=>typeof r=='function'?r(u):r;
 const P=[];for(let i=0;i<=n;i++)P.push(cv.getPointAt(i/n));
 for(let s=0;s<3;s++)tube(P.map((p,i)=>{const u=i/n,q=(u*tw+s/3)*2*Math.PI+ph;return p.clone().addScaledVector(f.normals[i],Math.cos(q)*R(u)*.52).addScaledVector(f.binormals[i],Math.sin(q)*R(u)*.52)}),u=>R(u)*.56,cols[s],closed)}
export const rope=(a,b,r0,r1,tw=5,bend=V(0,0,0))=>braid([0,.25,.5,.75,1].map(u=>a.clone().lerp(b,u).addScaledVector(bend,4*u*(1-u))),u=>F.lerp(r0,r1,u),{tw,n:80});
// the woven python's head: the three strands run into one skull, carved with the fruit's swirls
let hide;const hideTex=()=>hide??=canv(1024,512,g=>{for(let s=0;s<6;s++){g.fillStyle='#'+STR[s%3].toString(16);g.fillRect(s*1024/6,0,171,512);g.strokeStyle='#1c1220';g.lineWidth=9;g.beginPath();g.moveTo(s*1024/6,0);g.lineTo(s*1024/6,512);g.stroke();g.lineWidth=8;g.lineCap='round';for(const y of[150,290,430]){g.beginPath();for(let a=0;a<15;a+=.2)g.lineTo(s*1024/6+85+Math.cos(a+s)*a*4.1,y+Math.sin(a+s)*a*3.6);g.stroke()}}});
export function snakeHead(p,dir,k,open){const G=new T.Group;G.position.copy(p);G.quaternion.setFromRotationMatrix(new T.Matrix4().lookAt(dir,V(0,0,0),V(0,1,0)));G.scale.setScalar(k);tmp.add(G);
 const ball=(par,x,y,z,sx,sy,sz,m,o=.035,e=0)=>{const g=new T.SphereGeometry(1,40,28);g.rotateX(Math.PI/2);const q=new T.Mesh(g,m),w=new T.Mesh(g,ink),B=new T.Group;B.position.set(x,y,z);B.rotation.z=e;q.scale.set(sx,sy,sz);w.scale.set(sx+o,sy+o,sz+o);B.add(q,w);par.add(B);return B};
 const skin=toon(0xffffff,{map:hideTex()}),dark=toon(0x7a1430),white=toon(0xfff6e0),gold=toon(0xffc62e);
 const up=new T.Group,lo=new T.Group;up.rotation.x=-open*.2;lo.rotation.x=open*.85;G.add(up,lo);
 ball(up,0,.2,.45,.62,.34,.95,skin);ball(lo,0,-.12,.4,.52,.17,.88,skin);ball(G,0,.03,-.2,.62,.46,.6,skin);
 ball(up,0,.06,.45,.52,.2,.84,dark,0);ball(lo,0,-.02,.4,.43,.12,.78,dark,0);
 const fang=(par,x,y,z,l,d)=>{for(const[o,m]of[[0,white],[.022,ink]]){const c=new T.Mesh(new T.ConeGeometry(.075+o,l+o*3,16),m);c.position.set(x,y-d*l/2,z);c.rotation.x=d>0?Math.PI:0;par.add(c)}};
 for(const s of[-1,1]){fang(up,s*.27,.02,1.08,.46,1);fang(lo,s*.24,.02,1.0,.26,-1);
  ball(up,s*.42,.42,.5,.2,.2,.2,gold,.03);const pu=new T.Mesh(new T.SphereGeometry(1,20,14),new T.MeshBasicMaterial({color:INK}));pu.scale.set(.05,.15,.06);pu.position.set(s*.47,.44,.67);up.add(pu);
  ball(up,s*.42,.57,.47,.26,.085,.27,skin,.03,s*.45)}
 const tg=[];for(let i=0;i<=14;i++){const u=i/14;tg.push(V(.05*Math.sin(u*5),.0+.1*Math.sin(u*4.2)-.06*u,.5+u*1.0))}const T0=tmp.children.length;tube(tg,.05,0xd8322a);for(const s of[-1,1])tube([0,.5,1].map(u=>tg[14].clone().add(V(s*.16*u,.05*u,.2*u))),u=>.045*(1-u*.7),0xd8322a);for(const m of tmp.children.slice(T0))lo.add(m)}
// ---- posing
const bone=n=>H.getNormalizedBoneNode(n),Q={};
export function reset(){H.resetNormalizedPose();for(const n of['leftHand','rightHand','leftUpperArm','rightUpperArm']){raw(n).scale.setScalar(1)}for(const s of['left','right']){const r=raw(s+'Hand');r.userData.p??=r.position.clone();r.position.copy(r.userData.p)}}
export const rot=(n,x=0,y=0,z=0)=>bone(n).quaternion.copy(flip(E(x,y,z)));
const worldOf=b=>{const q=b.getWorldQuaternion(new T.Quaternion),R=new T.Quaternion(0,1,0,0);return q.multiply(R.invert())};
const setW=(n,q)=>{const b=bone(n);b.parent.updateWorldMatrix(true,false);const pw=worldOf(b.parent),l=pw.invert().multiply(q);b.quaternion.copy(flip(l));b.updateWorldMatrix(false,true)};
const frame=(d,n)=>new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(d,n,d.clone().cross(n)));
const sub=(a,b)=>a.multiply(b.invert());
export const pos=n=>{const b=bone(n);b.updateWorldMatrix(true,false);return b.getWorldPosition(V())};
export function arm(s,to,pole,hand,palm){ // wrist to `to`, elbow towards `pole`; hand: finger direction, palm: palm direction
 const L=s=='left',up=s+'UpperArm',lo=s+'LowerArm',ha=s+'Hand',a=pos(up),l1=a.distanceTo(pos(lo)),l2=pos(lo).distanceTo(pos(ha)),d=to.clone().sub(a),D=Math.min(d.length(),(l1+l2)*.999);d.normalize();
 const pl=pole.clone().addScaledVector(d,-pole.dot(d)).normalize(),c=(l1*l1+D*D-l2*l2)/(2*l1*D),el=a.clone().addScaledVector(d,l1*c).addScaledVector(pl,l1*Math.sqrt(Math.max(0,1-c*c))),w=a.clone().addScaledVector(d,D);
 const u=el.clone().sub(a).normalize(),f=w.clone().sub(el).normalize();let n=pl.clone().cross(d).normalize().negate();n=d.clone().cross(pl).normalize().negate();
 const rest=frame(V(L?1:-1,0,0),V(0,L?-1:1,0));n=V().crossVectors(pl.clone().negate(),d).normalize();n.multiplyScalar(-1);const nn=V().crossVectors(u,f);if(nn.length()>.02)n.copy(nn.normalize());else n.crossVectors(d,pl.clone().negate()).normalize();
 setW(up,sub(frame(u,V().crossVectors(V().crossVectors(u,n),u).negate().normalize().negate()),rest.clone()));setW(lo,sub(frame(f,n),rest.clone()));
 if(hand){const h=hand.clone().normalize(),p=palm.clone().addScaledVector(h,-palm.dot(h)).normalize();setW(ha,sub(frame(h,p),frame(V(L?1:-1,0,0),V(0,-1,0))))}}
export function fingers(s,c,th=1,spread=0){const k=s=='left'?-1:1;['Index','Middle','Ring','Little'].forEach((f,i)=>{rot(s+f+'Proximal',0,k*spread*(1.5-i)*-.12,k*c*1.45);rot(s+f+'Intermediate',0,0,k*c*1.75);rot(s+f+'Distal',0,0,k*c*1.1)});
 rot(s+'ThumbMetacarpal',th*.5,k*th*.35*-1,0);rot(s+'ThumbProximal',0,k*th*-.55,k*.35*th);rot(s+'ThumbDistal',0,k*th*-.95,0)}
export function leg(s,to,pole,yaw=0){const up=s+'UpperLeg',lo=s+'LowerLeg',ft=s+'Foot',a=pos(up),l1=a.distanceTo(pos(lo)),l2=pos(lo).distanceTo(pos(ft)),d=to.clone().sub(a),D=Math.min(d.length(),(l1+l2)*.999);d.normalize();const pl=pole.clone().addScaledVector(d,-pole.dot(d)).normalize(),c=(l1*l1+D*D-l2*l2)/(2*l1*D),el=a.clone().addScaledVector(d,l1*c).addScaledVector(pl,l1*Math.sqrt(Math.max(0,1-c*c))),w=a.clone().addScaledVector(d,D);
 const n=d.clone().cross(pl).normalize(),r=frame(V(0,-1,0),V(0,-1,0).cross(V(0,0,1)));setW(up,sub(frame(el.clone().sub(a).normalize(),n),r.clone()));setW(lo,sub(frame(w.clone().sub(el).normalize(),n),r.clone()));setW(ft,E(0,yaw,0))}
export const hips=(x,y,z)=>{const b=bone('hips'),r=H.normalizedRestPose.hips.position;b.position.set(r[0]-x,r[1]+y,r[2]-z)};
export const face=o=>{for(const k of Object.keys(v.expressionManager.expressionMap))v.expressionManager.setValue(k,o[k]||0)};
export function wind(d,p){v.springBoneManager.joints.forEach(j=>{j.settings.gravityDir.copy(d.clone().normalize());j.settings.gravityPower=p})}
export function solve(dt=1/60,n=1){for(let i=0;i<n;i++)v.update(dt);v.scene.updateMatrixWorld(true)}
export const wp=n=>raw(n).getWorldPosition(V());
export function sprite(tex,p,size,cam,roll=0){const m=new T.Mesh(new T.PlaneGeometry(size,size),new T.MeshBasicMaterial({map:tex,transparent:true,alphaTest:.5}));m.position.copy(p);m.quaternion.copy(cam.quaternion);m.rotateZ(roll);tmp.add(m);return m}
