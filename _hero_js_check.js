
// -- 1. BACKGROUND DOTS (cursor-reactive, full viewport) ---------------------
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
  const g = bgCtx.createRadialGradient(W/2,H/2,0,W/2,H/2,Math.max(W,H)*0.78);
  g.addColorStop(0,'rgba(14,22,58,1)');
  g.addColorStop(0.45,'rgba(7,11,32,1)');
  g.addColorStop(1,'rgba(3,5,15,1)');
  bgCtx.fillStyle = g; bgCtx.fillRect(0,0,W,H);
  const pg = bgCtx.createRadialGradient(W/2,H*0.33,0,W/2,H*0.33,H*0.4);
  pg.addColorStop(0,'rgba(109,40,217,0.2)');
  pg.addColorStop(0.55,'rgba(76,29,149,0.08)');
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

// -- 2. PARTICLE SPHERE (bright dot cloud, whisper-faint links, cursor-reactive)
const sc = document.getElementById('sphereCanvas');
const sx = sc.getContext('2d');
const SW = sc.width, SH = sc.height;         // 1880 x 940 (2x for crisp dots)
const CX = SW/2, CY = SH/2, R = 446;
const TAU = Math.PI*2;

// Fibonacci-sphere point cloud: even, organic dot distribution
const NUM = 262, NODES = [];
{
  const GA = Math.PI*(3-Math.sqrt(5));
  for (let i=0; i<NUM; i++) {
    const y = 1-(i/(NUM-1))*2;
    const rr = Math.sqrt(Math.max(0,1-y*y));
    const th = GA*i;
    const rnd = Math.random();
    const c = rnd<0.06 ? '#5EEAD4' : rnd<0.16 ? '#FFFFFF' : rnd<0.34 ? '#A78BFA' : '#C4B5FD';
    NODES.push({ x: Math.cos(th)*rr, y: y, z: Math.sin(th)*rr,
                 c: c, ph: Math.random()*TAU, sp: 0.010+Math.random()*0.018 });
  }
}
// Sparse network: link only near neighbours (keeps lines subtle)
const EDGES = [];
{
  const TH2 = 0.27*0.27;
  for (let i=0; i<NUM; i++)
    for (let j=i+1; j<NUM; j++) {
      const dx=NODES[i].x-NODES[j].x, dy=NODES[i].y-NODES[j].y, dz=NODES[i].z-NODES[j].z;
      if (dx*dx+dy*dy+dz*dz < TH2) EDGES.push([i,j]);
    }
}

// Cursor tracking (canvas-internal coordinates) + smooth sphere tilt
let cmx=-99999, cmy=-99999, tTiltX=0, tTiltY=0, tiltX=0, tiltY=0, autoRot=0;
function trackCursor(clientX, clientY) {
  const rect = sc.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  cmx = (clientX-rect.left)*(SW/rect.width);
  cmy = (clientY-rect.top)*(SH/rect.height);
  tTiltY = Math.max(-1, Math.min(1, (cmx-CX)/CX))*0.5;
  tTiltX = Math.max(-1, Math.min(1, (cmy-CY)/CY))*0.32;
}
window.addEventListener('mousemove', e => trackCursor(e.clientX, e.clientY));
window.addEventListener('mouseleave', () => { cmx=cmy=-99999; tTiltX=tTiltY=0; });

const PROJ = new Array(NUM);
function drawSphere() {
  sx.clearRect(0,0,SW,SH);
  tiltX += (tTiltX-tiltX)*0.05;
  tiltY += (tTiltY-tiltY)*0.05;
  autoRot += 0.0018;
  const ry = autoRot+tiltY, rx = tiltX;
  const cx1=Math.cos(rx), sx1=Math.sin(rx), cy1=Math.cos(ry), sy1=Math.sin(ry);
  for (let i=0; i<NUM; i++) {
    const p = NODES[i];
    const y1 = p.y*cx1 - p.z*sx1;
    const z1 = p.y*sx1 + p.z*cx1;
    const x2 = p.x*cy1 + z1*sy1;
    const z2 = -p.x*sy1 + z1*cy1;
    const f = (4.6/(4.6-z2))*0.84;
    PROJ[i] = { X: CX+x2*R*f, Y: CY+y1*R*f, z: z2, c: p.c, ph: p.ph, sp: p.sp };
  }
  // soft core glow behind the logo
  const gw = sx.createRadialGradient(CX,CY,0,CX,CY,R*1.04);
  gw.addColorStop(0,'rgba(109,40,217,0.16)');
  gw.addColorStop(0.62,'rgba(76,29,149,0.05)');
  gw.addColorStop(1,'rgba(0,0,0,0)');
  sx.fillStyle = gw; sx.fillRect(0,0,SW,SH);
  // lines: very faint, depth-graded, revealed near the cursor
  sx.lineWidth = 1.15;
  for (let k=0; k<EDGES.length; k++) {
    const a = PROJ[EDGES[k][0]], b = PROJ[EDGES[k][1]];
    const depth = (a.z+b.z)*0.5;
    let alpha = 0.065 + 0.10*(depth*0.5+0.5);
    const near = Math.min(Math.hypot(a.X-cmx,a.Y-cmy), Math.hypot(b.X-cmx,b.Y-cmy));
    if (near < 260) alpha += (1-near/260)*0.14;
    if (alpha <= 0.02) continue;
    sx.strokeStyle = 'rgba(167,139,250,'+alpha.toFixed(3)+')';
    sx.beginPath(); sx.moveTo(a.X,a.Y); sx.lineTo(b.X,b.Y); sx.stroke();
  }
  // dots: the bright, glowing majority (pulse + brighten around the cursor)
  const t = performance.now()*0.001;
  for (let i=0; i<NUM; i++) {
    const p = PROJ[i];
    const depth = p.z*0.5+0.5;
    const tw = Math.sin(t*(p.sp*60)+p.ph)*0.07;
    let alpha = Math.min(1, 0.10+depth*0.90+tw);
    let radius = (1.0+depth*1.9)*2;
    let boost = 0;
    const d = Math.hypot(p.X-cmx, p.Y-cmy);
    if (d < 250) { boost = 1-d/250; alpha = Math.min(1, alpha+boost*0.55); radius *= 1+boost*0.55; }
    if (depth > 0.35 || boost > 0) {
      sx.globalAlpha = alpha*0.13 + boost*0.12;
      sx.fillStyle = p.c;
      sx.beginPath(); sx.arc(p.X,p.Y,radius*3.2,0,TAU); sx.fill();
    }
    sx.globalAlpha = alpha;
    sx.fillStyle = boost>0.5 ? '#F5F3FF' : p.c;
    sx.beginPath(); sx.arc(p.X,p.Y,radius,0,TAU); sx.fill();
  }
  sx.globalAlpha = 1;
  requestAnimationFrame(drawSphere);
}
drawSphere();

// -- 3. NAV BUTTON -> STREAMLIT ROUTING --------------------------------------
function nav(v){ window.parent.postMessage({type:'streamlit:setComponentValue',value:v},'*'); }
document.getElementById('btn-signin').onclick = ()=>nav('signin');
document.getElementById('btn-create').onclick = ()=>nav('signup');
document.getElementById('btn-admin').onclick  = ()=>nav('admin');
document.getElementById('cta-btn').onclick    = ()=>nav('signin');
