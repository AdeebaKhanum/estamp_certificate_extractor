# -*- coding: utf-8 -*-
"""Apply the landing-page + PDF-stack changes to app.py in one pass."""
import re, sys

with open("app.py", "r", encoding="utf-8") as f:
    src = f.read()

# ─────────────────────────────────────────────────────────────────────────────
# 1. New PARTICLE_HERO_HTML
# ─────────────────────────────────────────────────────────────────────────────
NEW_HERO = '''PARTICLE_HERO_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body {
    width: 100%; height: 100%;
    overflow: hidden;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #060B18;
    user-select: none;
  }
  #bgCanvas {
    position: fixed; top: 0; left: 0;
    width: 100vw; height: 100vh;
    z-index: 0; pointer-events: none;
  }
  #page {
    position: relative; z-index: 10;
    width: 100vw; height: 100vh;
    display: flex; flex-direction: column; align-items: center;
    overflow: hidden;
  }
  #navbar {
    width: 100%; display: flex; align-items: center;
    justify-content: flex-end;
    padding: 18px 40px;
    position: relative; z-index: 20;
  }
  #nav-btns { display: flex; align-items: center; gap: 10px; }
  .nav-btn {
    padding: 9px 22px; border-radius: 999px; font-size: 13.5px;
    font-weight: 600; cursor: pointer; transition: all 0.2s ease;
    letter-spacing: 0.1px; font-family: 'Inter', sans-serif;
  }
  .nav-btn-outline {
    background: transparent;
    border: 1.5px solid rgba(255,255,255,0.22);
    color: #E2E8F0;
  }
  .nav-btn-outline:hover {
    border-color: rgba(167,139,250,0.65); color: #FFFFFF;
    background: rgba(139,92,246,0.12);
  }
  .nav-btn-primary {
    background: linear-gradient(135deg, #7C3AED 0%, #9333EA 100%);
    border: none; color: #FFFFFF;
    box-shadow: 0 4px 18px rgba(139,92,246,0.5);
  }
  .nav-btn-primary:hover {
    box-shadow: 0 6px 26px rgba(139,92,246,0.65);
    transform: translateY(-1px);
  }
  #hero-body {
    flex: 1; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 0 24px 28px; gap: 0;
  }
  #orb-wrap {
    position: relative; width: 100%; max-width: 1200px; height: 420px;
    display: flex; align-items: center; justify-content: center;
  }
  #sphereCanvas {
    position: absolute; top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    width: 840px; height: 420px; max-width: 98vw;
    pointer-events: none;
  }
  #hero-logo {
    position: relative; z-index: 5;
    width: min(640px, 86vw); display: block;
    filter: drop-shadow(0 0 22px rgba(150,90,245,0.42)) drop-shadow(0 0 64px rgba(120,60,230,0.30));
  }
  #hero-text { text-align: center; max-width: 780px; }
  #headline {
    font-size: clamp(30px, 3.6vw, 54px);
    font-weight: 800; color: #FFFFFF;
    line-height: 1.13; letter-spacing: -1px;
    margin-bottom: 10px;
  }
  #headline-gradient {
    background: linear-gradient(90deg, #38BDF8 0%, #818CF8 45%, #C084FC 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    display: block;
  }
  #subtext {
    font-size: 15px; font-weight: 400; color: #8FA3BF;
    line-height: 1.68; max-width: 560px;
    margin: 0 auto 26px;
  }
  #cta-btn {
    display: inline-flex; align-items: center; gap: 10px;
    padding: 14px 34px;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 60%, #A855F7 100%);
    border: none; border-radius: 999px; color: #FFFFFF;
    font-size: 15px; font-weight: 700; letter-spacing: 0.1px;
    cursor: pointer; box-shadow: 0 8px 28px rgba(139,92,246,0.48);
    transition: all 0.22s ease; font-family: 'Inter', sans-serif;
  }
  #cta-btn:hover { transform: translateY(-2px); box-shadow: 0 12px 36px rgba(139,92,246,0.62); }
  #cta-caption { margin-top: 13px; font-size: 12.5px; color: #475569; font-weight: 500; }
</style>
</head>
<body>
<canvas id="bgCanvas"></canvas>
<div id="page">
  <nav id="navbar">
    <div id="nav-btns">
      <button class="nav-btn nav-btn-outline" id="btn-signin">Sign In</button>
      <button class="nav-btn nav-btn-primary" id="btn-create">Create Account</button>
      <button class="nav-btn nav-btn-outline" id="btn-admin">Admin Portal</button>
    </div>
  </nav>

  <div id="hero-body">
    <div id="orb-wrap">
      <canvas id="sphereCanvas" width="1680" height="840"></canvas>
      <img id="hero-logo" src="data:image/png;base64,__LOGO_B64__" width="996" height="299" alt="PrimeDocs - Way Easy" draggable="false">
    </div>
    <div id="hero-text">
      <div id="headline">
        Extract e-Stamp Certificates
        <span id="headline-gradient">in Seconds, Not Hours</span>
      </div>
      <div id="subtext">
        Drop in a scanned certificate or a 200-page booklet - PrimeDocs reads every stamp,<br>
        finds each certificate number and hands you a clean Excel.<br>
        Accurate, private, offline.
      </div>
      <button id="cta-btn" type="button">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="16 16 12 12 8 16"></polyline>
          <line x1="12" y1="12" x2="12" y2="21"></line>
          <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"></path>
        </svg>
        Get Started Now <span>&#8594;</span>
      </button>
      <div id="cta-caption">No installation. No data leaves your device.</div>
    </div>
  </div>
</div>

<script>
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
const SW = sc.width, SH = sc.height;         // 1680 x 840 (2x for crisp dots)
const CX = SW/2, CY = SH/2, R = 402;
const TAU = Math.PI*2;

// Fibonacci-sphere point cloud: even, organic dot distribution
const NUM = 240, NODES = [];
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
  sx.lineWidth = 1.05;
  for (let k=0; k<EDGES.length; k++) {
    const a = PROJ[EDGES[k][0]], b = PROJ[EDGES[k][1]];
    const depth = (a.z+b.z)*0.5;
    let alpha = 0.045 + 0.075*(depth*0.5+0.5);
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
    let alpha = Math.min(1, 0.22+depth*0.78+tw);
    let radius = (1.05+depth*1.75)*2;
    let boost = 0;
    const d = Math.hypot(p.X-cmx, p.Y-cmy);
    if (d < 250) { boost = 1-d/250; alpha = Math.min(1, alpha+boost*0.55); radius *= 1+boost*0.55; }
    sx.globalAlpha = alpha*0.13 + boost*0.12;
    sx.fillStyle = p.c;
    sx.beginPath(); sx.arc(p.X,p.Y,radius*3.2,0,TAU); sx.fill();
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
</script>
</body>
</html>
"""'''

start = src.index('PARTICLE_HERO_HTML = """')
end_marker = '\n\n\ndef render_auth_page():'
end = src.index(end_marker, start)
src = src[:start] + NEW_HERO + src[end:]

# ─────────────────────────────────────────────────────────────────────────────
# 2. Logo base64 injection right after the constant
# ─────────────────────────────────────────────────────────────────────────────
inject_anchor = '''</html>
"""


def render_auth_page():'''
assert inject_anchor in src
src = src.replace(inject_anchor, '''</html>
"""

PARTICLE_HERO_HTML = PARTICLE_HERO_HTML.replace("__LOGO_B64__", LOGO_CLEAN_B64)


def render_auth_page():''')

# ─────────────────────────────────────────────────────────────────────────────
# 3. components.html: taller iframe + real-time routing on click
# ─────────────────────────────────────────────────────────────────────────────
old_call = '        components.html(PARTICLE_HERO_HTML, height=720, scrolling=False)'
new_call = '''        hero_nav = components.html(PARTICLE_HERO_HTML, height=848, scrolling=False)
        if hero_nav in ("signin", "signup", "admin"):
            st.session_state["auth_mode"] = hero_nav
            st.rerun()'''
assert old_call in src
src = src.replace(old_call, new_call)

# ─────────────────────────────────────────────────────────────────────────────
# 4. Pillow imports (report Section 8: Pillow = image preprocessing before OCR)
# ─────────────────────────────────────────────────────────────────────────────
old_imp = 'import pytesseract\n'
assert src.count(old_imp) == 1
src = src.replace(old_imp, 'import pytesseract\nfrom PIL import Image, ImageOps\nimport io\n')

# ─────────────────────────────────────────────────────────────────────────────
# 5. Pillow normalisation helper (report Stage 3: image inputs normalised)
# ─────────────────────────────────────────────────────────────────────────────
render_anchor = '    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR if pix.n == 4 else cv2.COLOR_RGB2BGR)\n'
assert render_anchor in src
src = src.replace(render_anchor, render_anchor + '''

def normalize_uploaded_image(data: bytes):
    """Pillow preprocessing stage (report Stage 3 / Section 8):
    applies EXIF orientation and normalises any colour mode to RGB
    before the OpenCV + Tesseract recognition stage."""
    img = Image.open(io.BytesIO(data))
    img = ImageOps.exif_transpose(img)
    if img.mode != "RGB":
        if img.mode in ("P", "LA", "PA") or "A" in img.mode:
            rgba = img.convert("RGBA")
            bg = Image.new("RGB", rgba.size, (255, 255, 255))
            bg.paste(rgba, mask=rgba.split()[-1])
            img = bg
        else:
            img = img.convert("RGB")
    return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
''')

# ─────────────────────────────────────────────────────────────────────────────
# 6. Use Pillow normalisation on the image-upload path
# ─────────────────────────────────────────────────────────────────────────────
old_decode = '''                    file_bytes = np.frombuffer(uploaded.getbuffer(), np.uint8)
                    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                    if img is None:
                        raise ValueError("Failed to decode image buffer.")'''
new_decode = '''                    raw_bytes = bytes(uploaded.getbuffer())
                    try:
                        img = normalize_uploaded_image(raw_bytes)  # Pillow pass
                    except Exception:
                        img = None
                    if img is None:
                        img = cv2.imdecode(np.frombuffer(raw_bytes, np.uint8), cv2.IMREAD_COLOR)
                    if img is None:
                        raise ValueError("Failed to decode image buffer.")'''
assert old_decode in src
src = src.replace(old_decode, new_decode)

with open("app.py", "w", encoding="utf-8") as f:
    f.write(src)

print("All 6 patches applied OK")
