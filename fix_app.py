import sys

NEW_HTML = '''PARTICLE_HERO_HTML = """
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
    justify-content: space-between;
    padding: 18px 40px 18px 36px;
    position: relative; z-index: 20;
  }
  #logo-wrap { display: flex; align-items: center; gap: 11px; cursor: default; }
  #logo-icon { width: 44px; height: 44px; flex-shrink: 0; }
  #logo-text { display: flex; flex-direction: column; line-height: 1.05; }
  #logo-name { font-size: 20px; font-weight: 800; letter-spacing: -0.3px; color: #FFFFFF; }
  #logo-name span { color: #2DD4BF; }
  #logo-tagline { font-size: 9px; font-weight: 600; letter-spacing: 3.5px; color: #2DD4BF; text-transform: uppercase; margin-top: 2px; }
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
  #sphereCanvas { width: 360px; height: 310px; display: block; margin-bottom: -24px; }
  #hero-text { text-align: center; max-width: 780px; }
  #headline {
    font-size: clamp(28px, 3.6vw, 50px);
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
    <div id="logo-wrap">
      <svg id="logo-icon" viewBox="0 0 44 44" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="22" cy="22" r="21" fill="#130828" stroke="rgba(167,139,250,0.22)" stroke-width="1"/>
        <path d="M22 4.5 A17.5 17.5 0 1 1 4.5 22" stroke="#A855F7" stroke-width="3" stroke-linecap="round" fill="none"/>
        <path d="M22 4.5 A17.5 17.5 0 0 0 4.5 22" stroke="#7C3AED" stroke-width="3" stroke-linecap="round" fill="none"/>
        <path d="M10.5 29.5 Q17 10 33 17 Q25 31 12.5 35 Z" fill="#0D9488" opacity="0.88"/>
        <path d="M10.5 29.5 Q17 10 33 17" stroke="#2DD4BF" stroke-width="1.9" stroke-linecap="round" fill="none"/>
        <circle cx="27" cy="16" r="3.8" fill="#C084FC"/>
        <circle cx="27" cy="16" r="2" fill="#FFFFFF" opacity="0.88"/>
      </svg>
      <div id="logo-text">
        <span id="logo-name">Prime<span>Docs</span></span>
        <span id="logo-tagline">&#8212; WAY EASY &#8212;</span>
      </div>
    </div>
    <div id="nav-btns">
      <button class="nav-btn nav-btn-outline" id="btn-signin">Sign In</button>
      <button class="nav-btn nav-btn-primary" id="btn-create">Create Account</button>
      <button class="nav-btn nav-btn-outline" id="btn-admin">Admin Portal</button>
    </div>
  </nav>

  <div id="hero-body">
    <canvas id="sphereCanvas" width="720" height="620"></canvas>
    <div id="hero-text">
      <div id="headline">
        Extract e-Stamp Certificates
        <span id="headline-gradient">in Seconds, Not Hours</span>
      </div>
      <div id="subtext">
        Drop in a scanned certificate or a 200-page booklet &#8212; PrimeDocs reads every stamp,
        finds each certificate number and hands you a clean Excel.
        Accurate, private, offline.
      </div>
      <button id="cta-btn" type="button">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="16 16 12 12 8 16"></polyline>
          <line x1="12" y1="12" x2="12" y2="21"></line>
          <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"></path>
        </svg>
        Get Started Now &#8594;
      </button>
      <div id="cta-caption">No installation. No data leaves your device.</div>
    </div>
  </div>
</div>

<script>
// ── 1. BACKGROUND DOTS (cursor-reactive, full viewport) ──────────────────────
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

// ── 2. WIREFRAME SPHERE ───────────────────────────────────────────────────────
const sc = document.getElementById('sphereCanvas');
const sx = sc.getContext('2d');
const SW=sc.width, SH=sc.height;
const CX=SW/2, CY=SH/2, SR=185;
const LAT=18, LON=18;
let rot=0;

function proj(phi,theta,ry) {
  const x0=SR*Math.sin(phi)*Math.cos(theta), y0=SR*Math.cos(phi), z0=SR*Math.sin(phi)*Math.sin(theta);
  const x=x0*Math.cos(ry)+z0*Math.sin(ry), y=y0, z=-x0*Math.sin(ry)+z0*Math.cos(ry);
  const sc2=700/(700+z+60);
  return {sx:CX+x*sc2, sy:CY+y*sc2, z, sc:sc2};
}

function drawSph() {
  sx.clearRect(0,0,SW,SH);
  for(let i=0;i<=LAT;i++){
    const phi=(Math.PI*i)/LAT;
    sx.beginPath();
    for(let j=0;j<=LON;j++){
      const p=proj(phi,(2*Math.PI*j)/LON,rot);
      j===0?sx.moveTo(p.sx,p.sy):sx.lineTo(p.sx,p.sy);
    }
    sx.strokeStyle='rgba(130,90,250,0.32)'; sx.lineWidth=0.7; sx.stroke();
  }
  for(let j=0;j<=LON;j++){
    const theta=(2*Math.PI*j)/LON;
    sx.beginPath();
    for(let i=0;i<=LAT;i++){
      const p=proj((Math.PI*i)/LAT,theta,rot);
      i===0?sx.moveTo(p.sx,p.sy):sx.lineTo(p.sx,p.sy);
    }
    sx.strokeStyle='rgba(99,102,241,0.28)'; sx.lineWidth=0.7; sx.stroke();
  }
  const DC=['#E879F9','#2DD4BF','#C084FC','#60A5FA','#818CF8'];
  for(let i=0;i<=LAT;i++){
    for(let j=0;j<=LON;j++){
      const p=proj((Math.PI*i)/LAT,(2*Math.PI*j)/LON,rot);
      const depth=(p.z+SR*1.6)/(SR*3.2);
      const alpha=Math.max(0,depth)*0.88;
      if(alpha<0.05) continue;
      const col=DC[(i+j)%DC.length];
      const r=Math.max(0.8,2.0*p.sc*0.88);
      sx.beginPath(); sx.arc(p.sx,p.sy,r*3.8,0,Math.PI*2);
      sx.fillStyle=col; sx.globalAlpha=alpha*0.11; sx.fill();
      sx.beginPath(); sx.arc(p.sx,p.sy,r,0,Math.PI*2);
      sx.fillStyle=col; sx.globalAlpha=alpha; sx.fill();
    }
  }
  const gw=sx.createRadialGradient(CX,CY,0,CX,CY,SR*0.95);
  gw.addColorStop(0,'rgba(109,40,217,0.2)');
  gw.addColorStop(0.65,'rgba(76,29,149,0.05)');
  gw.addColorStop(1,'rgba(0,0,0,0)');
  sx.globalAlpha=1; sx.fillStyle=gw; sx.fillRect(0,0,SW,SH);
  rot+=0.004;
  requestAnimationFrame(drawSph);
}
drawSph();

// ── 3. NAV ROUTING ────────────────────────────────────────────────────────────
function nav(v){
  try {
    const labels = {signin:'Sign In', signup:'Create Account', admin:'Admin Portal'};
    const btns = window.parent.document.querySelectorAll('button');
    for (const b of btns) {
      if ((b.innerText||'').trim() === labels[v]) { b.click(); return; }
    }
  } catch(e) {}
}
document.getElementById('btn-signin').onclick = ()=>nav('signin');
document.getElementById('btn-create').onclick = ()=>nav('signup');
document.getElementById('btn-admin').onclick  = ()=>nav('admin');
document.getElementById('cta-btn').onclick    = ()=>nav('signin');
</script>
</body>
</html>
"""

'''

NEW_RENDER = '''def render_auth_page():
    mode = st.session_state.get("auth_mode", "hero")

    if mode == "hero":
        st.markdown(
            """
            <style>
                html, body, .stApp, .main, .block-container {
                    overflow: hidden !important;
                    padding: 0 !important; margin: 0 !important;
                    max-width: 100% !important;
                    height: 100vh !important; max-height: 100vh !important;
                }
                header[data-testid="stHeader"] { display: none !important; }
                footer { display: none !important; }
                #MainMenu { display: none !important; }
                [data-testid="stToolbar"] { display: none !important; }
                [data-testid="stDecoration"] { display: none !important; }
                [data-testid="stStatusWidget"] { display: none !important; }
                .stApp button { cursor: pointer !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )

        components.html(PARTICLE_HERO_HTML, height=720, scrolling=False)

        # Hidden fallback Streamlit buttons for navigation routing
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Sign In", key="hero_signin_fallback", use_container_width=True):
                st.session_state["auth_mode"] = "signin"
                st.rerun()
        with col2:
            if st.button("Create Account", key="hero_signup_fallback", use_container_width=True):
                st.session_state["auth_mode"] = "signup"
                st.rerun()
        with col3:
            if st.button("Admin Portal", key="hero_admin_fallback", use_container_width=True):
                st.session_state["auth_mode"] = "admin"
                st.rerun()

'''

with open('app.py', encoding='utf-8') as f:
    lines = f.readlines()

print(f'Total lines: {len(lines)}')

# Find bounds
# PARTICLE_HERO_HTML starts at line 624 (0-indexed: 623)
# render_auth_page starts at line 977 (0-indexed: 976)
# We need to find where render_auth_page's hero block ends (before else:)

hero_start = 623  # 0-indexed, line 624
func_start = 976  # 0-indexed, line 977

# Find end of hero mode block (the else: line)
else_line = None
for i in range(func_start, min(func_start+100, len(lines))):
    if lines[i].strip().startswith('else:'):
        else_line = i
        break

print(f'hero_start: {hero_start+1}, func_start: {func_start+1}, else_line: {else_line+1 if else_line else None}')

# Build new content:
# Keep lines 0..hero_start-1 (before PARTICLE_HERO_HTML)
# Insert NEW_HTML
# Insert NEW_RENDER
# Then keep from else_line onwards (the auth portal else block)
new_lines = lines[:hero_start]
new_lines.append('\n')
new_lines.append(NEW_HTML)
new_lines.append('\n')
new_lines.append(NEW_RENDER)
# Add the else block
if else_line:
    new_lines.extend(lines[else_line:])

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f'New total lines: {len(new_lines)}')
print('Done!')
