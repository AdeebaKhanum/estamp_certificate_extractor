# -*- coding: utf-8 -*-
"""
Helper script to update PARTICLE_HERO_HTML with:
1. Pure, focused, full-screen interactive Geodesic Plexus Sphere centered exactly around the PrimeDocs logo,
   matching the reference video/screenshot (deep navy background, purple grid, glowing purple/violet plexus sphere,
   cursor rotation + inertia, smooth interactive responsiveness, and top-right sleek Sign In / Create Account buttons).
"""
import sys

NEW_HTML_CONTENT = r'''PARTICLE_HERO_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body {
    width: 100vw; height: 100vh;
    overflow: hidden;
    background: #080a14;
    font-family: 'Plus Jakarta Sans', sans-serif;
    user-select: none;
    -webkit-user-select: none;
  }
  #bgCanvas {
    position: fixed; top: 0; left: 0;
    width: 100vw; height: 100vh;
    z-index: 1; pointer-events: none;
  }
  #sphereCanvas {
    position: fixed; top: 0; left: 0;
    width: 100vw; height: 100vh;
    z-index: 2;
    cursor: grab;
  }
  #sphereCanvas:active {
    cursor: grabbing;
  }
  #centerOverlay {
    position: fixed;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    z-index: 10;
    pointer-events: none;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  #centerLogo {
    width: clamp(260px, 32vw, 440px);
    height: auto;
    filter: drop-shadow(0 0 25px rgba(168, 85, 247, 0.45)) drop-shadow(0 0 60px rgba(99, 102, 241, 0.25));
    animation: gentlePulse 6s ease-in-out infinite alternate;
  }
  @keyframes gentlePulse {
    0% { transform: scale(0.985); filter: drop-shadow(0 0 20px rgba(168, 85, 247, 0.4)) drop-shadow(0 0 50px rgba(99, 102, 241, 0.2)); }
    100% { transform: scale(1.015); filter: drop-shadow(0 0 32px rgba(168, 85, 247, 0.6)) drop-shadow(0 0 80px rgba(99, 102, 241, 0.35)); }
  }
  #topNav {
    position: fixed;
    top: 28px; right: 36px;
    z-index: 20;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .nav-btn {
    padding: 11px 26px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 700;
    font-family: inherit;
    cursor: pointer;
    transition: all 0.24s cubic-bezier(0.16, 1, 0.3, 1);
    letter-spacing: 0.2px;
  }
  .nav-btn-ghost {
    background: rgba(18, 22, 38, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #E2E8F0;
    backdrop-filter: blur(8px);
  }
  .nav-btn-ghost:hover {
    background: rgba(139, 92, 246, 0.18);
    border-color: rgba(168, 85, 247, 0.6);
    color: #FFFFFF;
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(139, 92, 246, 0.25);
  }
  .nav-btn-primary {
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #A855F7 100%);
    border: none;
    color: #FFFFFF;
    box-shadow: 0 4px 20px rgba(139, 92, 246, 0.45);
  }
  .nav-btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 28px rgba(168, 85, 247, 0.65);
  }
</style>
</head>
<body>
<canvas id="bgCanvas"></canvas>
<canvas id="sphereCanvas"></canvas>

<div id="centerOverlay">
  <img id="centerLogo" src="__LOGO_B64__" alt="PrimeDocs — WAY EASY">
</div>

<nav id="topNav">
  <button class="nav-btn nav-btn-ghost" id="btn-admin">Admin</button>
  <button class="nav-btn nav-btn-ghost" id="btn-signup">Create Account</button>
  <button class="nav-btn nav-btn-primary" id="btn-signin">Sign In</button>
</nav>

<script>
// ── 1. BACKGROUND GRID & SCATTERED AMBIENT DOTS ──────────────────────────────
const bgCanvas = document.getElementById('bgCanvas');
const bgCtx = bgCanvas.getContext('2d');
let W = window.innerWidth, H = window.innerHeight, dpr = window.devicePixelRatio || 1;

function resizeBg() {
  W = window.innerWidth; H = window.innerHeight;
  dpr = window.devicePixelRatio || 1;
  bgCanvas.width = W * dpr; bgCanvas.height = H * dpr;
  bgCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resizeBg();
window.addEventListener('resize', resizeBg);

// Ambient floating particles
const BG_DOTS_COUNT = 90;
const bgDots = [];
for (let i = 0; i < BG_DOTS_COUNT; i++) {
  bgDots.push({
    x: Math.random() * W,
    y: Math.random() * H,
    vx: (Math.random() - 0.5) * 0.25,
    vy: (Math.random() - 0.5) * 0.25,
    r: Math.random() * 1.4 + 0.6,
    alpha: Math.random() * 0.4 + 0.15,
    phase: Math.random() * Math.PI * 2
  });
}

function renderBackground(time) {
  bgCtx.clearRect(0, 0, W, H);

  // Deep dark navy backdrop
  const grad = bgCtx.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, Math.max(W, H) * 0.75);
  grad.addColorStop(0, '#0f1426');
  grad.addColorStop(0.55, '#090b16');
  grad.addColorStop(1, '#05070e');
  bgCtx.fillStyle = grad;
  bgCtx.fillRect(0, 0, W, H);

  // Subtle background coordinate grid lines (matching reference image)
  bgCtx.strokeStyle = 'rgba(99, 102, 241, 0.05)';
  bgCtx.lineWidth = 1;
  bgCtx.beginPath();
  const step = 64;
  for (let x = 0.5; x <= W; x += step) {
    bgCtx.moveTo(x, 0); bgCtx.lineTo(x, H);
  }
  for (let y = 0.5; y <= H; y += step) {
    bgCtx.moveTo(0, y); bgCtx.lineTo(W, y);
  }
  bgCtx.stroke();

  // Central purple glow behind sphere
  const centerGlow = bgCtx.createRadialGradient(W / 2, H / 2, 40, W / 2, H / 2, Math.min(W, H) * 0.48);
  centerGlow.addColorStop(0, 'rgba(139, 92, 246, 0.18)');
  centerGlow.addColorStop(0.5, 'rgba(99, 102, 241, 0.06)');
  centerGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
  bgCtx.fillStyle = centerGlow;
  bgCtx.fillRect(0, 0, W, H);

  // Draw ambient floating dust dots
  for (const p of bgDots) {
    p.x += p.vx; p.y += p.vy;
    if (p.x < 0) p.x = W; if (p.x > W) p.x = 0;
    if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;
    const pulse = 0.7 + Math.sin(time * 0.002 + p.phase) * 0.3;
    bgCtx.beginPath();
    bgCtx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    bgCtx.fillStyle = '#C084FC';
    bgCtx.globalAlpha = p.alpha * pulse;
    bgCtx.fill();
  }
  bgCtx.globalAlpha = 1;
}

// ── 2. INTERACTIVE 3D GEODESIC PLEXUS SPHERE ─────────────────────────────────
const sCanvas = document.getElementById('sphereCanvas');
const sCtx = sCanvas.getContext('2d');

function resizeSphere() {
  sCanvas.width = W * dpr;
  sCanvas.height = H * dpr;
  sCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
resizeSphere();
window.addEventListener('resize', resizeSphere);

// Generate evenly spaced nodes on a unit sphere via Golden Spiral / Fibonacci
const NUM_NODES = 145;
const rawNodes = [];
const phi = Math.PI * (3 - Math.sqrt(5)); // ~2.399963 rads golden angle
for (let i = 0; i < NUM_NODES; i++) {
  const y = 1 - (i / (NUM_NODES - 1)) * 2; // from 1 down to -1
  const radius = Math.sqrt(Math.max(0, 1 - y * y));
  const theta = phi * i;
  const x = Math.cos(theta) * radius;
  const z = Math.sin(theta) * radius;
  const isMajor = (i % 7 === 0);
  rawNodes.push({
    x, y, z,
    isMajor,
    twinkleOffset: Math.random() * Math.PI * 2,
    baseRadius: isMajor ? 3.0 : 1.7
  });
}

// Pre-calculate edges (pairs whose distance on unit sphere is within threshold)
const LINK_MAX_DIST = 0.38;
const LINK_DIST_SQ = LINK_MAX_DIST * LINK_MAX_DIST;
const edges = [];
for (let i = 0; i < NUM_NODES; i++) {
  for (let j = i + 1; j < NUM_NODES; j++) {
    const dx = rawNodes[i].x - rawNodes[j].x;
    const dy = rawNodes[i].y - rawNodes[j].y;
    const dz = rawNodes[i].z - rawNodes[j].z;
    if (dx*dx + dy*dy + dz*dz < LINK_DIST_SQ) {
      edges.push([i, j]);
    }
  }
}

// 3D Rotation angles & Smooth Inertia Interaction
let rotX = 0.15;
let rotY = 0.0;
let velX = 0.0002;
let velY = 0.0035; // default smooth auto-rotation
let isDragging = false;
let lastPointerX = 0, lastPointerY = 0;

// Cursor Interaction (mousemove tilts + drag rotates)
window.addEventListener('pointerdown', (e) => {
  if (e.target.closest('#topNav')) return;
  isDragging = true;
  lastPointerX = e.clientX;
  lastPointerY = e.clientY;
});

window.addEventListener('pointermove', (e) => {
  if (isDragging) {
    const dx = e.clientX - lastPointerX;
    const dy = e.clientY - lastPointerY;
    velY = dx * 0.004;
    velX = dy * 0.004;
    lastPointerX = e.clientX;
    lastPointerY = e.clientY;
  } else {
    // Gentle cursor magnetic influence when hovering
    const normX = (e.clientX - W / 2) / (W / 2);
    const normY = (e.clientY - H / 2) / (H / 2);
    velY += normX * 0.00018;
    velX += normY * 0.00012;
  }
});

window.addEventListener('pointerup', () => { isDragging = false; });
window.addEventListener('pointercancel', () => { isDragging = false; });

// Main Animation Loop
function animate(time) {
  renderBackground(time);

  // Sphere parameters
  const CX = W / 2;
  const CY = H / 2;
  // Radius scales cleanly to fit viewport while leaving breathing room
  const SPHERE_RADIUS = Math.min(W * 0.35, H * 0.42, 380);

  // Apply velocities with smooth damping
  rotY += velY;
  rotX += velX;
  velY = velY * 0.965 + 0.0018 * 0.035; // smooth return to base rotation
  velX = velX * 0.95;

  const cosY = Math.cos(rotY), sinY = Math.sin(rotY);
  const cosX = Math.cos(rotX), sinX = Math.sin(rotX);

  // Project nodes into 3D camera space
  const projected = new Array(NUM_NODES);
  for (let i = 0; i < NUM_NODES; i++) {
    const n = rawNodes[i];
    // Rotate Y
    const x1 = n.x * cosY + n.z * sinY;
    const z1 = -n.x * sinY + n.z * cosY;
    // Rotate X
    const y2 = n.y * cosX - z1 * sinX;
    const z2 = n.y * sinX + z1 * cosX;

    // Perspective projection (camera at distance 3.2)
    const perspective = 3.2 / (3.2 + z2);
    projected[i] = {
      sx: CX + x1 * SPHERE_RADIUS * perspective,
      sy: CY + y2 * SPHERE_RADIUS * perspective,
      z: z2,
      scale: perspective,
      isMajor: n.isMajor,
      baseRadius: n.baseRadius,
      twinkleOffset: n.twinkleOffset
    };
  }

  // 1. Draw connecting lines between plexus nodes
  sCtx.lineWidth = 0.9;
  for (let e = 0; e < edges.length; e++) {
    const p1 = projected[edges[e][0]];
    const p2 = projected[edges[e][1]];
    // Average depth from -1 (back) to +1 (front)
    const avgZ = (p1.z + p2.z) * 0.5;
    const depthAlpha = Math.max(0.04, (avgZ + 1.0) / 2.0); // 0.04 to 1.0

    sCtx.beginPath();
    sCtx.moveTo(p1.sx, p1.sy);
    sCtx.lineTo(p2.sx, p2.sy);
    // Gradient line color based on depth
    sCtx.strokeStyle = `rgba(167, 139, 250, ${(depthAlpha * 0.42).toFixed(3)})`;
    sCtx.stroke();
  }

  // 2. Draw glowing nodes
  for (let i = 0; i < NUM_NODES; i++) {
    const p = projected[i];
    const depth = (p.z + 1.0) / 2.0; // 0 (back) to 1 (front)
    if (depth < 0.05) continue;

    const twinkle = 0.8 + Math.sin(time * 0.003 + p.twinkleOffset) * 0.2;
    const radius = p.baseRadius * p.scale * (0.6 + depth * 0.6) * twinkle;
    const alpha = (0.2 + depth * 0.8) * twinkle;

    // Outer glow for major hubs
    if (p.isMajor || radius > 2.0) {
      sCtx.beginPath();
      sCtx.arc(p.sx, p.sy, radius * 3.4, 0, Math.PI * 2);
      sCtx.fillStyle = '#E879F9';
      sCtx.globalAlpha = alpha * 0.22;
      sCtx.fill();
    }

    // Node core
    sCtx.beginPath();
    sCtx.arc(p.sx, p.sy, Math.max(0.7, radius), 0, Math.PI * 2);
    sCtx.fillStyle = p.isMajor ? '#FFFFFF' : '#D8B4FE';
    sCtx.globalAlpha = alpha;
    sCtx.fill();
  }
  sCtx.globalAlpha = 1;

  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);

// ── 3. NAVIGATION ROUTING TO STREAMLIT ────────────────────────────────────────
function nav(mode) {
  try {
    const labelMap = { signin: 'Sign In', signup: 'Create Account', admin: 'Admin Portal' };
    const targetLabel = labelMap[mode];
    const parentButtons = window.parent.document.querySelectorAll('button');
    for (const btn of parentButtons) {
      if ((btn.innerText || '').trim() === targetLabel) {
        btn.click();
        return;
      }
    }
  } catch (err) {}
  window.parent.postMessage({ type: 'streamlit:setComponentValue', value: mode }, '*');
}

document.getElementById('btn-signin').onclick = () => nav('signin');
document.getElementById('btn-signup').onclick = () => nav('signup');
document.getElementById('btn-admin').onclick  = () => nav('admin');

function fitFrame() {
  try {
    const fe = window.frameElement;
    if (fe) {
      fe.style.height = window.parent.innerHeight + 'px';
      fe.style.width = '100vw';
    }
  } catch(e) {}
}
fitFrame();
try { window.parent.addEventListener('resize', fitFrame); } catch(e) {}
</script>
</body>
</html>"""
'''

with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Locate PARTICLE_HERO_HTML = """ ... """
start_marker = 'PARTICLE_HERO_HTML = """'
end_marker = '"""\nPARTICLE_HERO_HTML = PARTICLE_HERO_HTML.replace("__LOGO_B64__"'

start_idx = text.find(start_marker)
end_idx = text.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print(f"Error: Markers not found! start_idx={start_idx}, end_idx={end_idx}")
    sys.exit(1)

# Keep up to start_idx, insert NEW_HTML_CONTENT, then continue from end_marker after """
updated_text = text[:start_idx] + NEW_HTML_CONTENT.strip() + '\n' + text[end_idx:]

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(updated_text)

print("Successfully updated PARTICLE_HERO_HTML in app.py!")
