import * as X from './hero.js';import {T,V,S,INK} from './hero.js';
const U=new URL(location).searchParams,only=U.get('only')?.split(',');
const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
const cam=new T.PerspectiveCamera(40,86/120,.02,30),L=T.MathUtils.lerp,cl=T.MathUtils.clamp,sm=(a,b,x)=>T.MathUtils.smoothstep(x,a,b);
const mix=(a,b,k)=>a.map((q,i)=>L(q,b[i],k)),vv=a=>V(...a);
const look=(p,l,f,roll=0)=>{cam.fov=f;cam.position.copy(p);cam.up.set(0,1,0);cam.lookAt(l);cam.rotateZ(roll);cam.updateProjectionMatrix();cam.updateMatrixWorld(true)};
const cp=(x,y,d)=>{const h=Math.tan(cam.fov*Math.PI/360)*d;return V(x*h*cam.aspect,y*h,-d).applyMatrix4(cam.matrixWorld)}; // screen -1..1 at distance d
const px=p=>{const q=p.clone().project(cam);return[(q.x+1)*430,(1-q.y)*600]};
const fr=await new T.TextureLoader().loadAsync('/fruit.webp');fr.colorSpace=T.SRGBColorSpace;
const bitten=(()=>{const i=fr.image,c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d');g.drawImage(i,0,0);const s=i.width/340;g.scale(s,s);
 const bite=(x,y,q)=>{g.globalCompositeOperation='source-atop';g.fillStyle='#1c1220';g.beginPath();g.arc(x,y,q+13,0,7);g.fill();g.fillStyle='#fff3d6';g.beginPath();g.arc(x,y,q+9,0,7);g.fill();g.globalCompositeOperation='destination-out';g.beginPath();g.arc(x,y,q,0,7);g.fill()};
 bite(132,96,34);bite(176,92,38);bite(222,98,34);g.fillRect(0,0,340,86);g.fillRect(0,0,100,112);g.fillRect(252,0,88,112);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t})();
await X.load();
const pop=(i,a,b)=>{const u=cl((i-a)/(b-a),0,1);return 1+2.2*(u-1)**3+1.2*(u-1)**2}; // eases out past 1 and settles
const MAD={BRW_Angry:1,EYE_Angry:.8,MTH_Angry:.6,MTH_I:.5},YELL={BRW_Angry:1,EYE_Angry:.8,MTH_A:1,MTH_Angry:.25},GRIN={BRW_Angry:.9,EYE_Angry:.5,MTH_Joy:.8};
const STR3=[0xd455ab,0x7a4fe0,0xf2a227];
const SH={
 front:{n:13,f:i=>{const w=pop(i,2,6),k=Math.max(0,w),sp=i*.16;look(V(L(-.35,.1,cl(k,0,1)),L(1.3,.95,cl(k,0,1)),L(1.8,2.5,k)),V(0,L(1.42,1.22,cl(k,0,1)),0),50,-.05);
  X.hips(0,-.08,0);X.rot('hips',0,-.15,0);X.rot('spine',-.05,.05,.05);X.rot('chest',-.05,.1,0);X.rot('head',L(-.15,.08,k),L(-.3,.05,k),.06);X.leg('left',V(.26,.1,.12),V(.4,0,1),.5);X.leg('right',V(-.26,.1,-.08),V(-.4,0,1),-.4);
  X.arm('right',V(L(-.22,-.3,k),L(1.6,1.84,k),L(.26,.05,k)),V(-1,-.3,-.2),V(0,1,.1),V(0,0,1));X.fingers('right',.95);for(const j of['Proximal','Intermediate','Distal'])X.rot('rightIndex'+j,0,0,0);
  X.arm('left',V(L(.3,.52,k),L(1.0,1.12,k),L(.1,.2,k)),V(.6,-1,-.4),V(.7,-.1,.7),V(0,-1,.2));X.fingers('left',.15,.3,1);X.wind(V(0,.6,-.6),.3+k);
  return{m:k>.4?GRIN:MAD,go(){const tip=X.wp('rightIndexDistal').add(V(0,.09,0)),q=cl(k,0,1.1),R=L(.11,.8,q),c=tip.lerp(V(0,1.03,0),cl(k,0,1));
   for(let r=0;r<3;r++){const e=new T.Euler(.42+.05*Math.sin(sp*3+r*2),0,(r-1)*Math.PI/3+.1*Math.sin(sp*2),'ZXY'),pts=[];for(let a=0;a<24;a++){const b=a/24*2*Math.PI;pts.push(V(Math.cos(b),0,Math.sin(b)).multiplyScalar(R).applyEuler(e).add(c))}X.braid(pts,L(.018,.04,q),{tw:27,ph:sp*9,closed:true,n:260})}},rw:V(.5,.35,-.8),cw:V(.5,.45,-1),t:i*.07}}},
 back:{n:13,f:i=>{const k=pop(i,2,6),w=cl(k,0,1),b=Math.sin(i*.55)*.02;look(V(L(.1,-.3,w),L(1.25,.8,w),L(1.9,2.2,w)),V(L(0,.04,w),L(1.3,1.38,w),0),L(46,58,w),.07*w);
  X.hips(-.2*w,L(-.06,-.16,w),0);X.rot('hips',0,L(-.35,.25,w),0);X.rot('spine',.08,L(-.2,.15,w),0);X.rot('chest',.05,L(-.2,.15,w),0);X.rot('head',L(0,.05,w),L(.5,-.35,w),0);X.leg('right',V(-.46,.1,.3*w),V(-.3,0,1),0);X.leg('left',V(.2,.1,-.35*w),V(.4,0,1),.5);
  X.arm('right',V(L(-.24,-.5,w),L(1.25,1.3,w),L(.1,.42,w)),V(-.6,-1,-.3),V(-.05,.12,1),V(0,-1,.2));X.fingers('right',L(1,.05,w),.3,1);
  X.arm('left',V(L(.22,.42,w),L(1.2,1.0,w),L(.24,-.05,w)),V(.7,-.5,-.6),V(0,.4,.7),V(-1,0,0));X.fingers('left',1);X.wind(V(.2,.3,-1),.4+w);
  return{m:w>.4?YELL:MAD,go(){if(k<.02)return;const h=V(L(.6,.38,w),L(.3,1.42,k)+b,L(-.9,.42,k)),pts=[V(-1.5,-.2,-1.1),V(-1.05,.75,-1.0),V(-.55,1.5,-.95),V(-.05,2.02*w,-.85),V(.36,L(.5,2.06,w),-.55),V(.46,L(.4,1.9,w)+b,-.12)].map((p,j)=>p.add(V(.03*Math.sin(i*.5+j),0,0)));const d=V(-.42,-.42,1).normalize();pts.push(h.clone().addScaledVector(d,-.12));X.braid(pts,u=>.19+.05*Math.sin(u*Math.PI),{tw:5.5,n:170});X.snakeHead(h,d,.45,.25+.5*cl((i-3)/3,0,1)+.06*Math.sin(i))},rw:V(.3,.2,-1),cw:V(.5,.2,-1),t:i*.07}}},
 data:{n:14,f:i=>{const H=.4,up=[1,3,5].map(a=>cl(pop(i,a,a+2.4),0,1.15)),y=H*(up[0]+up[1]+up[2]),w=y/(3*H),land=[3,5,7].includes(i)?.06:0;look(V(-.25,L(1.0,.72,w),L(2.4,3.8,w)),V(0,L(1.2,1.86,w),0),L(46,50,w),-.03);
  const cr=i<8?.13+land:.02;X.hips(0,y-cr,0);X.rot('spine',-.05+cr*.8,0,0);X.rot('chest',-.05,0,0);X.rot('head',.12,.15,.04);X.leg('left',V(.24,y+.1,.05),V(.6,0,1),.5);X.leg('right',V(-.24,y+.1,.0),V(-.6,0,1),-.5);
  if(i<8){X.arm('left',V(.4,y+1.02,.3),V(.8,-.4,-.4),V(.4,-.5,.7),V(0,-1,0));X.arm('right',V(-.4,y+1.02,.3),V(-.8,-.4,-.4),V(-.4,-.5,.7),V(0,-1,0));X.fingers('left',.1,.4,1);X.fingers('right',.1,.4,1)}else{X.arm('left',V(.2,y+1.0,.05),V(1,.1,-.3),V(-.6,-.6,.4),V(-1,0,0));X.arm('right',V(-.2,y+1.0,.05),V(-1,.1,-.3),V(.6,-.6,.4),V(1,0,0));X.fingers('left',.9);X.fingers('right',.9)}X.wind(V(.8,.35,-.3),.8);
  return{m:i<8?MAD:GRIN,go(){const C=[0xd455ab,0x7a4fe0,0xf2a227],D=[0xee8ccb,0xa583f5,0xffc65c],E=[0xa8327f,0x5733b0,0xc97a10];for(let t=0;t<3;t++){const top=y-H*t;if(top<-.25)continue;for(let q=0;q<3;q++){const pts=[];for(let a=0;a<28;a++){const b=a/28*2*Math.PI;pts.push(V(Math.cos(b)*.6,top-.07-q*.128,Math.sin(b)*.6))}X.braid(pts,.068,{tw:20,closed:true,n:300,ph:q+t,cols:[C[t],D[t],E[t]]})}
    if(!t){const s=[];for(let a=0;a<=220;a++){const u=a/220;s.push(V(Math.cos(u*28)*u*.52,top-.035,Math.sin(u*28)*u*.52))}X.tube(s,.05,C[0])}}},rw:V(1,.2,-.3),cw:V(1,.3,-.4),t:i*.07}}},
 weave:{n:10,f:i=>{const k=pop(i,3,6),w=cl(k,0,1.1);look(V(0,L(1.3,1.1,w),L(1.6,1.95,w)),V(0,L(1.42,1.32,w),0),50);
  X.hips(0,-.06,0);X.rot('spine',L(.15,-.12,w),0,0);X.rot('chest',L(.12,-.12,w),0,0);X.rot('head',L(.3,-.05,w),0,0);X.leg('left',V(.3,.1,0),V(.4,0,1),.4);X.leg('right',V(-.3,.1,0),V(-.4,0,1),-.4);
  X.arm('left',V(L(-.1,.44,w),L(1.24,1.44,w),L(.3,.22,w)),V(1,-.7,-.2),V(L(-.7,.5,w),L(.6,.6,w),.5),V(0,L(.3,-.2,w),1));X.arm('right',V(L(.1,-.44,w),L(1.2,1.44,w),L(.36,.22,w)),V(-1,-.7,-.2),V(L(.7,-.5,w),L(.6,.6,w),.5),V(0,L(.3,-.2,w),1));X.fingers('left',.35,.6,1);X.fingers('right',.35,.6,1);X.wind(V(0,.7,-.6),.3+w);
  return{m:w>.4?YELL:MAD,glow:0xff9a10,go(){let z=0;for(const s of['left','right'])['Index','Middle','Ring','Little','Thumb'].forEach((f,j)=>{const a=X.wp(s+f+'Distal'),S1=s=='left'?1:-1,A=[1.15,.72,.2,-.35,1.5][j],e=cp(S1*Math.cos(A)*1.9,Math.sin(A)*1.7,1.5-.12*j),pts=[];const sl=(1-Math.min(1,w))*.16;for(let q=0;q<=20;q++){const u=q/20;pts.push(a.clone().lerp(e,u).add(V(0,-sl*4*u*(1-u)+.012*Math.sin(u*9+i*2+j)*w,0)))}X.tube(pts,.0085,STR3[z++%3])})},rw:V(.2,.8,-.5),cw:V(.1,.7,-1),t:i*.08}}},
 power:{n:12,f:i=>{const u=i/12,g=Math.min(1,i/4),j=Math.sin(i*2.4);look(V(.12,L(1.36,1.26,g),L(1.25,1.02,g)),V(0,1.45,0),42,-.06+.02*j);
  X.hips(0,-.03,0);X.rot('spine',.08,.1,0);X.rot('chest',.05,.05,0);X.rot('head',-.1*g+.02*j,-.12,.05);X.arm('left',V(.34,1.08,.2),V(.8,-.4,-.5),V(-.3,.9,.3),V(-1,0,-.3));X.arm('right',V(-.34,1.08,.2),V(-.8,-.4,-.5),V(.3,.9,.3),V(1,0,-.3));X.fingers('left',1);X.fingers('right',1);X.wind(V(.25*j,.8,-.5),1.5*g);
  return{m:g>.3?{BRW_Angry:1,EYE_Angry:.8,MTH_A:1,MTH_Angry:.25}:{BRW_Angry:1,EYE_Angry:.8,MTH_Angry:.6,MTH_I:.5},glow:g>.3?0xff9a10:0,go(){for(let q=0;q<7;q++){const A=-.35+q/6*(Math.PI+.7),e=V(Math.cos(A),Math.sin(A),0),l=(.35+1.0*g)*(1+.06*Math.sin(i*1.9+q));X.rope(V(e.x*.1,1.3+e.y*.1,-.3),V(e.x*l,1.35+e.y*l,-.42),.05,.02+.055*g,3.2,V(-e.y,e.x,0).multiplyScalar(.13*Math.sin(u*2*Math.PI+q*2)*(q%2?1:-1)))}},rw:V(.5,.8,-.3),t:u}}},
 find:{n:9,f:i=>{const u=cl(i/5,0,1),e=1-(1-u)**3,b=Math.sin(i*.9)*.006,y=L(.85,1.2,e)+b;look(V(-.3,1.46,1.5),V(0,1.38,0),31);X.rot('spine',L(.05,.02,e),0,0);X.rot('chest',.02,-.03,0);X.rot('head',L(.05,.2,e),L(.25,-.12,e),L(0,.1,e));
  X.arm('left',V(.15,y,.27),V(.6,-1,-.2),V(-.25,.75,.5),V(-1,0,.1));X.arm('right',V(-.15,y,.27),V(-.6,-1,-.2),V(.25,.75,.5),V(1,0,.1));X.fingers('left',.25,.3,1);X.fingers('right',.25,.3,1);X.wind(V(-1,.1,-.3),.25);
  return{m:{EYE_Surprised:.7*e,BRW_Joy:e,MTH_Joy:.9*e},go(){X.sprite(fr,V(0,y+.1,.34),.32,cam,b*4)},rw:V(-1,.15,-.4),t:i/12}}},
 chomp:{n:8,f:i=>{const u=cl(i/3,0,1),bit=i>=4,m=i==3?1:bit?[.1,.7,.1,.7][i%4]:.9,n=bit?[0,.012,0,.012][i%4]:0,y=L(1.15,1.33,u)+(bit?.085:0)+n;look(V(.3,1.4,1.32),V(0,1.44,0),31,.06);X.rot('spine',.04,0,0);X.rot('head',bit?.1+n*4:-.02,.12,-.1);
  X.arm('left',V(.14,y-.07,.24),V(.8,-.7,-.2),V(-.3,.7,.5),V(-1,0,.1));X.arm('right',V(-.14,y-.07,.24),V(-.8,-.7,-.2),V(.3,.7,.5),V(1,0,.1));X.fingers('left',.3,.3,1);X.fingers('right',.3,.3,1);X.wind(V(1,.1,-.3),.25);
  return{m:bit?{EYE_Joy:1,BRW_Joy:1,MTH_A:m*.7,MTH_Joy:.2}:{MTH_A:m,MTH_Surprised:0,BRW_Surprised:.6},go(){X.sprite(bit?bitten:fr,V(0,y+.03,bit?.2:.27),.29,cam,0)},rw:V(1,.15,-.4),t:i/12}}},
 deck:{n:1,f:i=>{look(V(.9,1.0,3.0),V(0,.92,0),39);X.rot('spine',-.05,.3,0);X.leg('left',V(.2,.1,.3),V(.2,0,1),.4);X.leg('right',V(-.2,.1,-.1),V(-.3,0,1),0);X.hips(0,-.06,0);X.arm('left',V(.55,1.45,.45),V(0,-1,0),V(.8,.2,.6),V(0,-1,0));X.fingers('left',.1);X.arm('right',V(-.2,1,.05),V(-1,.1,-.3),V(.6,-.6,.4),V(1,0,0));X.fingers('right',.9);X.rot('head',0,.6,0);X.wind(V(-1,.1,0),.6);return{m:{MTH_Joy:1,BRW_Joy:1},go(){},rw:V(-1,.2,-.2),cw:V(-1.1,.2,-.2),t:.2}}}};
const L0=(...a)=>window.L(...a);
const W=+U.get('w')||258,Hh=Math.round(W*120/86);r.setSize(W,Hh);
for(const[n,s]of Object.entries(SH)){if(only&&!only.includes(n))continue;for(let i=0;i<s.n;i++){X.clear();X.reset();const o=s.f(i);X.solve(1/60,i?3:60);X.morph(o.m||{});X.glow(o.glow);S.updateMatrixWorld(true);o.go();X.ribbon(o.t,o.rw);if(o.cw)X.cape(o.t,o.cw);r.render(S,cam);const b=await new Promise(z=>r.domElement.toBlob(z));await fetch(`/${n}_${String(i).padStart(2,'0')}.png`,{method:'POST',body:b})}}
fetch('/done',{method:'POST'});
