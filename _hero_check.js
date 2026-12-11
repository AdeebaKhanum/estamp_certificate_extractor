
// == 1. BACKGROUND: grid + glow + cursor-reactive dots ========================
const bgCanvas = document.getElementById('bgCanvas');
const bgCtx = bgCanvas.getContext('2d');
let W, H, dpr;
function resizeBg() {
  dpr = window.devicePixelRatio || 1;
  W = window.innerWidth; H = window.innerHeight;
  bgCanvas.width = W*dpr; bgCanvas.height = H*dpr;
  bgCtx.setTransform(dpr,0,0,dpr,0,0);
}
resizeBg();
window.addEventListener('resize', resizeBg);

function drawBg() {
  bgCtx.fillStyle = '#0B0D18';
  bgCtx.fillRect(0,0,W,H);
  // faint grid
  bgCtx.strokeStyle = 'rgba(148,163,184,0.05)';
  bgCtx.lineWidth = 1;
  bgCtx.beginPath();
  for (let gx=0.5; gx<=W; gx+=72) { bgCtx.moveTo(gx,0); bgCtx.lineTo(gx,H); }
  for (let gy=0.5; gy<=H; gy+=72) { bgCtx.moveTo(0,gy); bgCtx.lineTo(W,gy); }
  bgCtx.stroke();
  // soft central lift
  const g = bgCtx.createRadialGradient(W*0.5,H*0.44,0,W*0.5,H*0.44,Math.max(W,H)*0.55);
  g.addColorStop(0,'rgba(19,24,48,0.42)');
  g.addColorStop(0.55,'rgba(12,15,31,0.22)');
  g.addColorStop(1,'rgba(0,0,0,0)');
  bgCtx.fillStyle = g; bgCtx.fillRect(0,0,W,H);
  // purple glow around sphere area
  const pg = bgCtx.createRadialGradient(W*0.55,H*0.42,0,W*0.55,H*0.42,W*0.33);
  pg.addColorStop(0,'rgba(110,82,235,0.11)');
  pg.addColorStop(0.6,'rgba(88,60,200,0.05)');
  pg.addColorStop(1,'rgba(0,0,0,0)');
  bgCtx.fillStyle = pg; bgCtx.fillRect(0,0,W,H);
}

const COLORS = ['#38BDF8','#818CF8','#C084FC','#A855F7','#60A5FA','#E879F9','#93C5FD','#FFFFFF','#2DD4BF'];
const dots = [];
for (let i=0; i<165; i++) {
  const d = {
    x: Math.random(), y: Math.random(),
    bvx: (Math.random()-0.5)*0.3, bvy: (Math.random()-0.5)*0.3,
    vx: 0, vy: 0,
    r: Math.random()*1.65+0.55,
    c: COLORS[Math.floor(Math.random()*COLORS.length)],
    a: Math.random()*0.5+0.25,
    p: Math.random()*Math.PI*2,
    ps: 0.017+Math.random()*0.023
  };
  d.vx = d.bvx; d.vy = d.bvy;
  dots.push(d);
}

let mx=-9999, my=-9999;
window.addEventListener('mousemove', e => { mx=e.clientX; my=e.clientY; });
window.addEventListener('mouseleave', () => { mx=-9999; my=-9999; });

function animBg() {
  bgCtx.clearRect(0,0,W,H);
  drawBg();
  for (const d of dots) {
    let px=d.x*W, py=d.y*H;
    const ddx=mx-px, ddy=my-py, dist=Math.sqrt(ddx*ddx+ddy*ddy);
    if (dist<135 && dist>0) {
      const f=(135-dist)/135, ang=Math.atan2(ddy,ddx);
      d.vx -= Math.cos(ang)*f*0.4; d.vy -= Math.sin(ang)*f*0.4;
    }
    const spd=Math.sqrt(d.vx*d.vx+d.vy*d.vy);
    if (spd>2.3) { d.vx=d.vx/spd*2.3; d.vy=d.vy/spd*2.3; }
    d.vx=d.vx*0.93+d.bvx*0.07; d.vy=d.vy*0.93+d.bvy*0.07;
    d.x+=d.vx/W; d.y+=d.vy/H;
    if(d.x<-0.02) d.x=1.02; if(d.x>1.02) d.x=-0.02;
    if(d.y<-0.02) d.y=1.02; if(d.y>1.02) d.y=-0.02;
    d.p+=d.ps;
    const cr=d.r+Math.sin(d.p)*0.35;
    bgCtx.beginPath(); bgCtx.arc(px,py,Math.max(0.5,cr),0,Math.PI*2);
    bgCtx.fillStyle=d.c; bgCtx.globalAlpha=d.a; bgCtx.fill();
    if(cr>1.2){
      bgCtx.beginPath(); bgCtx.arc(px,py,cr*2.4,0,Math.PI*2);
      bgCtx.fillStyle=d.c; bgCtx.globalAlpha=d.a*0.13; bgCtx.fill();
    }
  }
  bgCtx.globalAlpha=1;
  requestAnimationFrame(animBg);
}
animBg();

// == 2. GEODESIC PLEXUS SPHERE (behind hero text) =============================
const sc = document.getElementById('sphereCanvas');
const sx = sc.getContext('2d');
let SD = 640, sdpr = 1;
function sizeSphere() {
  sdpr = window.devicePixelRatio || 1;
  SD = Math.max(430, Math.min(window.innerWidth*0.46, window.innerHeight*0.86, 830));
  sc.width = Math.round(SD*sdpr); sc.height = Math.round(SD*sdpr);
  sc.style.width = SD+'px'; sc.style.height = SD+'px';
  sx.setTransform(sdpr,0,0,sdpr,0,0);
}
sizeSphere();
window.addEventListener('resize', sizeSphere);

const NNODES = 105, LINK_D = 0.36, TILT = 0.42;
const nodes = [];
for (let i=0;i<NNODES;i++) {
  const y = 1 - (i/(NNODES-1))*2;
  const rr = Math.sqrt(Math.max(0,1-y*y));
  const th = i*2.399963;    nodes.push({ x:rr*Math.cos(th), y:y, z:rr*Math.sin(th), hub:(i%11===0), tw:Math.random()*Math.PI*2 });
}
let rot = 0;
function sphProj(n, ry) {
  const x1 = n.x*Math.cos(ry)+n.z*Math.sin(ry);
  const z1 = -n.x*Math.sin(ry)+n.z*Math.cos(ry);
  const y2 = n.y*Math.cos(TILT)-z1*Math.sin(TILT);
  const z2 = n.y*Math.sin(TILT)+z1*Math.cos(TILT);
  return {x:x1, y:y2, z:z2};
}
function drawSphere() {
  sx.clearRect(0,0,SD,SD);
  const CX=SD/2, CY=SD/2, SR=SD*0.455;
  const gg = sx.createRadialGradient(CX,CY,0,CX,CY,SR*1.18);
  gg.addColorStop(0,'rgba(109,80,235,0.15)');
  gg.addColorStop(0.6,'rgba(88,60,200,0.055)');
  gg.addColorStop(1,'rgba(0,0,0,0)');
  sx.fillStyle=gg; sx.fillRect(0,0,SD,SD);
  const P = nodes.map(n=>sphProj(n,rot));
  // connecting lines
  const LD2 = LINK_D*LINK_D;
  for (let i=0;i<NNODES;i++) {
    for (let j=i+1;j<NNODES;j++) {
      const a=P[i], b=P[j];
      const dx=a.x-b.x, dy=a.y-b.y, dz=a.z-b.z;
      if (dx*dx+dy*dy+dz*dz < LD2) {
        const depth = ((a.z+b.z)/2+1)/2;
        sx.strokeStyle = 'rgba(150,110,250,'+(0.18+depth*0.38).toFixed(3)+')';
        sx.lineWidth = 0.85;
        sx.beginPath();
        sx.moveTo(CX+a.x*SR, CY+a.y*SR);
        sx.lineTo(CX+b.x*SR, CY+b.y*SR);
        sx.stroke();
      }
    }
  }
  // nodes
  const now = performance.now();
  for (let i=0;i<NNODES;i++) {
    const p=P[i], n=nodes[i];
    const depth=(p.z+1)/2;
    const px=CX+p.x*SR, py=CY+p.y*SR;
    const twk=0.78+Math.sin(n.tw+now*0.0012)*0.22;
    const r=(n.hub?2.7:1.55)*twk*(0.6+depth*0.55);
    const alpha=0.16+depth*0.6;
    const col=n.hub?'#CBB6FF':'#9F7CFA';
    sx.beginPath(); sx.arc(px,py,r*2.7,0,Math.PI*2);
    sx.fillStyle=col; sx.globalAlpha=alpha*0.15; sx.fill();
    sx.beginPath(); sx.arc(px,py,r,0,Math.PI*2);
    sx.fillStyle=col; sx.globalAlpha=alpha; sx.fill();
  }
  sx.globalAlpha=1;
  rot += 0.0016;
  requestAnimationFrame(drawSphere);
}
drawSphere();

// == 3. NAV ROUTING + FULL-VIEWPORT FRAME =====================================
function nav(v){
  try {
    const labels = { signin:'Sign In', signup:'Create Account', admin:'Admin Portal' };
    const btns = window.parent.document.querySelectorAll('button');
    for (const b of btns) {
      if ((b.innerText||'').trim() === labels[v]) { b.click(); return; }
    }
  } catch(e) {}
  window.parent.postMessage({type:'streamlit:setComponentValue', value:v}, '*');
}
document.getElementById('btn-signin').onclick = ()=>nav('signin');
document.getElementById('btn-create').onclick = ()=>nav('signup');
document.getElementById('btn-admin').onclick  = ()=>nav('admin');
document.getElementById('cta-btn').onclick    = ()=>nav('signin');

function fitFrame(){
  try {
    const fe = window.frameElement;
    if (!fe) return;
    fe.style.height = window.parent.innerHeight + 'px';
    fe.style.width = '100%';
  } catch(e) {}
}
fitFrame();
try { window.parent.addEventListener('resize', fitFrame); } catch(e) {}
