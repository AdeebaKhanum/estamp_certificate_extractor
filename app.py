import os
import re
import tempfile
import concurrent.futures
from pathlib import Path
from datetime import datetime

import fitz
import cv2
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
import pytesseract
from PIL import Image, ImageOps
import io

import database

# ─── Tesseract Path (Cross-Platform) ──────────────────────────────────────────
import sys
if sys.platform == "win32" and Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe").exists():
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ─── DB Init ─────────────────────────────────────────────────────────────────
database.init_db()

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="e-Stamp Certificate Extractor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Modern Light Theme CSS ──────────────────────────────────────────────────
MODERN_LIGHT_THEME_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* ── Global App Canvas & Typography ── */
    html, body, .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: #0F172A !important;
        background-color: #F8FAFC !important;
        background-image: 
            radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.05) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(168, 85, 247, 0.04) 0px, transparent 50%),
            radial-gradient(at 50% 100%, rgba(59, 130, 246, 0.03) 0px, transparent 50%) !important;
        background-attachment: fixed !important;
        height: 100vh !important;
    }
    .main {
        overflow-y: auto !important;
    }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        max-width: 100% !important;
        overflow-y: auto !important;
    }
    footer { display: none !important; }
    header[data-testid="stHeader"] { background: transparent !important; }
    div[data-testid="stSidebarNav"] { display: none !important; }

    /* ── Headings & Text Classes ── */
    h1, h2, h3, h4, h5, h6 {
        color: #0F172A !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
    }
    .page-title { color: #0F172A !important; }
    .page-subtitle { color: #64748B !important; }
    .brand-title { color: #0F172A !important; }
    .user-name-title { color: #0F172A !important; }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
        box-shadow: 2px 0 16px rgba(15, 23, 42, 0.03) !important;
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] .stMarkdown {
        color: #1E293B;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: #F8FAFC !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        margin-bottom: 6px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label p,
    [data-testid="stSidebar"] [data-testid="stRadio"] label span {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 13.5px !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #F1F5F9 !important;
        border-color: #CBD5E1 !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover p {
        color: #0F172A !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: #EEF2FF !important;
        border: 1.5px solid #6366F1 !important;
        box-shadow: 0 2px 8px rgba(99, 102, 241, 0.12) !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {
        color: #4338CA !important;
        font-weight: 700 !important;
    }
    [data-testid="stSidebar"] [data-testid="stSlider"] label,
    [data-testid="stSidebar"] [data-testid="stSlider"] label p {
        color: #334155 !important;
        font-weight: 600 !important;
        font-size: 13px !important;
    }
    [data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stThumbValue"] {
        color: #4F46E5 !important;
        font-weight: 700 !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        background: #F8FAFC !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] details summary * {
        color: #334155 !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] .stButton > button {
        background: #F1F5F9 !important;
        color: #334155 !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: #E2E8F0 !important;
        border-color: #CBD5E1 !important;
        color: #0F172A !important;
    }

    /* ── File Uploader Dropzone ── */
    [data-testid="stFileUploader"] {
        background: transparent;
        padding-top: 8px;
        padding-bottom: 8px;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: #FFFFFF !important;
        border: 2px dashed #A5B4FC !important;
        border-radius: 18px !important;
        padding: 38px 24px !important;
        text-align: center !important;
        box-shadow: 0 4px 20px -2px rgba(99, 102, 241, 0.08) !important;
        transition: all 0.25s ease !important;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: #6366F1 !important;
        background: #FAF5FF !important;
        box-shadow: 0 8px 28px -4px rgba(99, 102, 241, 0.15) !important;
    }
    [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-testid="stFileUploaderDropzoneInstructions"] span {
        color: #0F172A !important;
        font-weight: 700 !important;
        font-size: 15px !important;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: #64748B !important;
        font-weight: 400 !important;
        font-size: 13px !important;
    }
    [data-testid="stFileUploaderDropzone"] button,
    [data-testid="stFileUploaderDropzone"] [data-testid="baseButton-secondary"] {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        padding: 10px 24px !important;
        margin-top: 10px !important;
        box-shadow: 0 4px 14px rgba(79, 70, 229, 0.3) !important;
    }
    [data-testid="stFileUploaderDropzone"] button:hover,
    [data-testid="stFileUploaderDropzone"] [data-testid="baseButton-secondary"]:hover {
        box-shadow: 0 6px 20px rgba(79, 70, 229, 0.45) !important;
    }
    [data-testid="stFileUploaderDropzone"] svg {
        fill: #6366F1 !important;
        color: #6366F1 !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
        background: #F1F5F9 !important;
        padding: 6px !important;
        border-radius: 14px !important;
        border: 1px solid #E2E8F0 !important;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px !important;
        background: transparent !important;
        padding: 9px 20px !important;
        border: none !important;
        transition: all 0.2s ease !important;
    }
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span {
        color: #64748B !important;
        font-weight: 600 !important;
        font-size: 13.5px !important;
    }
    .stTabs [data-baseweb="tab"]:hover p,
    .stTabs [data-baseweb="tab"]:hover span {
        color: #0F172A !important;
    }
    .stTabs [aria-selected="true"] {
        background: #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08) !important;
        border-bottom: 2px solid #4F46E5 !important;
    }
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span {
        color: #4F46E5 !important;
        font-weight: 700 !important;
    }

    /* ── Form Inputs ── */
    [data-testid="stForm"] {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 16px !important;
        padding: 26px !important;
        box-shadow: 0 6px 24px -2px rgba(15, 23, 42, 0.06) !important;
    }
    [data-testid="stForm"] label,
    [data-testid="stForm"] label p,
    [data-testid="stForm"] label span {
        color: #334155 !important;
        font-weight: 600 !important;
        font-size: 13.5px !important;
    }
    div[data-baseweb="input"] {
        background-color: #F8FAFC !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        transition: all 0.2s ease !important;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.15) !important;
        background-color: #FFFFFF !important;
    }
    div[data-baseweb="input"] input {
        color: #0F172A !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #94A3B8 !important;
    }

    /* ── Cards, Metrics, Badges, Buttons ── */
    .meta-pill {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        color: #475569 !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04) !important;
    }
    .glass-card {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.05), 0 2px 6px -1px rgba(15, 23, 42, 0.03) !important;
        margin-bottom: 20px !important;
    }
    .stat-card {
        background: #FFFFFF !important;
        border-radius: 16px !important;
        padding: 20px 22px !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 4px 16px -2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.03) !important;
        transition: all 0.25s ease-in-out !important;
        position: relative;
        overflow: hidden;
    }
    .stat-card:hover {
        transform: translateY(-2px) !important;
        border-color: #C7D2FE !important;
        box-shadow: 0 12px 24px -6px rgba(99, 102, 241, 0.15) !important;
    }
    .stat-icon {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        margin-bottom: 12px;
    }
    .stat-title {
        font-size: 12px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    .stat-value {
        font-size: 28px;
        font-weight: 800;
        color: #0F172A;
        margin-top: 4px;
    }
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        padding: 10px 20px !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: 0 4px 14px 0 rgba(79, 70, 229, 0.28) !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(79, 70, 229, 0.42) !important;
    }
    .stButton > button[kind="secondary"] {
        background: #FFFFFF !important;
        color: #334155 !important;
        border: 1px solid #CBD5E1 !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03) !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background: #F8FAFC !important;
        border-color: #94A3B8 !important;
        color: #0F172A !important;
        transform: translateY(-1px) !important;
    }
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
    }
    .badge-found { background: #DCFCE7 !important; color: #15803D !important; border: 1px solid #86EFAC !important; }
    .badge-dup   { background: #FFEDD5 !important; color: #C2410C !important; border: 1px solid #FDBA74 !important; }
    .badge-rev   { background: #FEF9C3 !important; color: #A16207 !important; border: 1px solid #FDE047 !important; }
    .badge-not   { background: #FEE2E2 !important; color: #B91C1C !important; border: 1px solid #FCA5A5 !important; }

    [data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03) !important;
    }
    [data-testid="stExpander"] details summary,
    [data-testid="stExpander"] details summary * {
        color: #0F172A !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
        color: #0F172A !important;
        font-weight: 800 !important;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
        color: #64748B !important;
        font-weight: 600 !important;
    }
    .stApp button { cursor: pointer !important; }

    /* Modern Alert & Notification styles */
    div[data-testid="stAlert"] {
        border-radius: 12px !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03) !important;
    }
</style>
"""
st.markdown(MODERN_LIGHT_THEME_CSS, unsafe_allow_html=True)

CERT_RE = re.compile(r"\b([1I|L]N)[-\s_:]*([A-Z0-9]{2})[-\s_:]*([A-Z0-9]{8,26})\b", re.I)
PHYSICAL_SERIAL_RE = re.compile(r"\b([0-9]{2}\s*[A-Z]{1,3}\s*[0-9]{5,7})\b", re.I)
PHYSICAL_SERIAL_ALT = re.compile(r"\b([A-Z]{2}\s*[0-9]{6})\b", re.I)

ALL_INDIAN_STATES = [
    "ANDHRA PRADESH", "ARUNACHAL PRADESH", "ASSAM", "BIHAR", "CHHATTISGARH",
    "GOA", "GUJARAT", "HARYANA", "HIMACHAL PRADESH", "JHARKHAND", "KARNATAKA",
    "KERALA", "MADHYA PRADESH", "MAHARASHTRA", "MANIPUR", "MEGHALAYA", "MIZORAM",
    "NAGALAND", "ODISHA", "ORISSA", "PUNJAB", "RAJASTHAN", "SIKKIM", "TAMIL NADU",
    "TELANGANA", "TRIPURA", "UTTAR PRADESH", "UTTARAKHAND", "WEST BENGAL", "DELHI",
    "CHANDIGARH", "PUDUCHERRY", "JAMMU & KASHMIR"
]

STATE_NAMES = {
    "UP": "Uttar Pradesh", "DL": "Delhi", "MH": "Maharashtra", "KA": "Karnataka",
    "GJ": "Gujarat", "TN": "Tamil Nadu", "RJ": "Rajasthan", "HR": "Haryana",
    "PB": "Punjab", "WB": "West Bengal", "MP": "Madhya Pradesh", "AP": "Andhra Pradesh",
    "TS": "Telangana", "TG": "Telangana", "KL": "Kerala", "BR": "Bihar",
    "CH": "Chandigarh", "UK": "Uttarakhand", "UT": "Uttarakhand", "CG": "Chhattisgarh",
    "OD": "Odisha", "OR": "Odisha", "JH": "Jharkhand", "AS": "Assam",
    "HP": "Himachal Pradesh", "GA": "Goa", "JK": "Jammu & Kashmir", "PY": "Puducherry",
}

def detect_state_from_text(text: str) -> str:
    if not text:
        return "—"
    for s in ALL_INDIAN_STATES:
        if re.search(r"\b" + re.escape(s) + r"\b", text, re.I):
            return "Odisha" if s.upper() in ["ODISHA", "ORISSA"] else s.title()
    return "—"

def get_state_from_cert(cert: str) -> str:
    if not cert:
        return "—"
    if cert.startswith("IN-") and len(cert) >= 5:
        code = cert[3:5].upper()
        return STATE_NAMES.get(code, f"State ({code})")
    return "—"

# ─── High-Accuracy & High-Speed OCR Helpers ───────────────────────────────────

def clean_ocr_text(text: str) -> str:
    if not text:
        return ""
    return text.replace("\r", " ").replace("\n", " ")

def normalize_cert_candidate(raw: str) -> str:
    if not raw:
        return ""
    s = raw.upper().strip()
    s = re.sub(r"[\s|:;,.\(\)\[\]]", "", s)
    s = s.replace("—", "-").replace("_", "-")

    # Fix OCR prefix confusion (1N-, LN-, |N- -> IN-)
    if s.startswith("1N-") or s.startswith("|N-") or s.startswith("LN-"):
        s = "IN-" + s[3:]
    elif s.startswith("1N") or s.startswith("|N") or s.startswith("LN"):
        s = "IN-" + s[2:]

    # Remove accidental trailing words attached by OCR
    for noise_word in ["CERTIFICATE", "CERTIFIC", "STOCK", "AMOUNT", "ISSUED", "DATE", "FIRST", "SECOND", "PARTY"]:
        if noise_word in s:
            s = s.split(noise_word)[0]

    # Match exact Indian e-Stamp format: IN-[StateCode 2 chars][12-16 digits + optional 1 check char]
    m_std = re.search(r"IN[-]?([A-Z0-9]{2})([0-9]{12,16}[A-Z0-9]?)", s)
    if m_std:
        st_code = m_std.group(1)
        if st_code == "0D": st_code = "OD"
        elif st_code == "0L": st_code = "DL"
        elif st_code == "0P": st_code = "UP"
        elif st_code == "1N": st_code = "TN"
        return f"IN-{st_code}{m_std.group(2)}"

    m = re.match(r"^IN[-]?([A-Z0-9]{2})([A-Z0-9]+)$", s)
    if m:
        st_code = m.group(1)
        if st_code == "0D": st_code = "OD"
        elif st_code == "0L": st_code = "DL"
        elif st_code == "0P": st_code = "UP"
        elif st_code == "1N": st_code = "TN"
        body = m.group(2)
        if len(body) > 17:
            body = body[:17]
        return f"IN-{st_code}{body}"
    return s


def find_stamp_identifier(text: str):
    """
    Extracts either Digital e-Stamp Certificate (IN-...) or Physical Stamp Serial.
    Returns: (identifier, state, method)
    """
    if not text:
        return None, "—", "not-found"
    text_clean = clean_ocr_text(text).upper()

    # 1. Digital e-Stamp Check (Label based)
    m = re.search(r"CERTIFICATE\s*NO\.?\s*[:\-]?\s*([1I|L]N[-\s_:]*[A-Z0-9\-\s]{8,35})", text_clean, re.I)
    if m:
        candidate = normalize_cert_candidate(m.group(1))
        hit = re.search(r"IN-[A-Z0-9]{2}[A-Z0-9]{8,24}", candidate)
        if hit:
            norm = hit.group(0)
            st_code = norm[3:5]
            st_name = STATE_NAMES.get(st_code, detect_state_from_text(text_clean))
            return norm, st_name, "digital-estamp-label"

    # 2. Digital e-Stamp Check (Pattern based)
    m = CERT_RE.search(text_clean)
    if m:
        raw_match = m.group(0)
        norm = normalize_cert_candidate(raw_match)
        if norm.startswith("IN-") and len(norm) >= 12:
            st_code = norm[3:5]
            st_name = STATE_NAMES.get(st_code, detect_state_from_text(text_clean))
            return norm, st_name, "digital-estamp-pattern"

    # 3. Physical Stamp Paper Serial Number Check (e.g. 83AA 136240 / 36AA 868471 / AC 123456)
    m_phys = PHYSICAL_SERIAL_RE.search(text_clean)
    if m_phys:
        serial = re.sub(r"\s+", " ", m_phys.group(1)).strip()
        st_name = detect_state_from_text(text_clean)
        return serial, st_name, "physical-stamp-serial"

    m_alt = PHYSICAL_SERIAL_ALT.search(text_clean)
    if m_alt:
        serial = re.sub(r"\s+", " ", m_alt.group(1)).strip()
        st_name = detect_state_from_text(text_clean)
        return serial, st_name, "physical-stamp-serial-alt"

    return None, "—", "not-found"


def render_page(page, dpi=150):
    scale = dpi / 72
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR if pix.n == 4 else cv2.COLOR_RGB2BGR)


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


def extract_stamp_from_image(img_bgr) -> tuple:
    """
    Ultra-Fast, High-Accuracy Cascaded OCR Engine.
    Uses prioritized multi-tier region cropping and color channel separation
    for 10x faster execution and high noise resistance.
    Returns: (identifier, state, method, confidence)
    """
    h, w = img_bgr.shape[:2]
    
    b, g, r = cv2.split(img_bgr)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    tess_cfg = "--oem 3 --psm 6"

    # ── Tier 1: Fast Green-Channel e-Stamp Certificate Header (~80ms) ──────────
    # Green channel naturally suppresses orange/red/gold security patterns
    crop_header = g[int(0.12*h):int(0.50*h), int(0.15*w):w]
    if crop_header.size > 0:
        if crop_header.shape[0] < 220:
            crop_header = cv2.resize(crop_header, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LINEAR)
        try:
            text1 = pytesseract.image_to_string(crop_header, config=tess_cfg)
            ident, st_name, method = find_stamp_identifier(text1)
            if ident:
                return ident, st_name, "fast-green-header", 0.99
        except Exception:
            pass

    # ── Tier 2: Top Banner Header for Physical Stamp Paper Serials (~70ms) ─────
    crop_top = gray[0:int(0.26*h), :]
    if crop_top.size > 0:
        try:
            text2 = pytesseract.image_to_string(crop_top, config=tess_cfg)
            ident, st_name, method = find_stamp_identifier(text2)
            if ident:
                return ident, st_name, "fast-top-header", 0.98
        except Exception:
            pass

    # ── Tier 3: Enhanced CLAHE Blue-Channel Header (~90ms) ────────────────────
    crop_mid = b[int(0.10*h):int(0.55*h), 0:w]
    if crop_mid.size > 0:
        try:
            clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(crop_mid)
            text3 = pytesseract.image_to_string(clahe, config=tess_cfg)
            ident, st_name, method = find_stamp_identifier(text3)
            if ident:
                return ident, st_name, "enhanced-clahe-blue", 0.97
        except Exception:
            pass

    # ── Tier 4: Optimized Full Page Grayscale (~120ms) ─────────────────────────
    try:
        # Scale down if very high resolution for speed
        if w > 1600:
            scale = 1600.0 / w
            gray_scaled = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        else:
            gray_scaled = gray

        text4 = pytesseract.image_to_string(gray_scaled, config=tess_cfg)
        ident, st_name, method = find_stamp_identifier(text4)
        if ident:
            return ident, st_name, "fast-full-gray", 0.95
    except Exception:
        pass

    # ── Tier 5: Otsu & Adaptive Threshold Fallback (Deep Scan) ────────────────
    try:
        _, otsu = cv2.threshold(gray_scaled, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        text5 = pytesseract.image_to_string(otsu, config="--oem 3 --psm 3")
        ident, st_name, method = find_stamp_identifier(text5)
        if ident:
            return ident, st_name, "fallback-otsu", 0.92
    except Exception:
        pass

    return "", "—", "not-found", 0.0


def extract_certificate_from_page(page, dpi: int = 150) -> tuple:
    """
    Extractor for PDF pages with instant digital text fallback and fast multi-channel OCR.
    Returns: (identifier, state, method, confidence)
    """
    # Pass 1: Native PDF Digital Text Layer (Instant < 5ms)
    try:
        pdf_text = page.get_text("text")
        if pdf_text and len(pdf_text.strip()) > 10:
            ident, st_name, method = find_stamp_identifier(pdf_text)
            if ident:
                return ident, st_name, f"native-pdf-{method}", 0.99
    except Exception:
        pass

    # Pass 2: Fast High-Accuracy Rendered Image Extraction
    img = render_page(page, dpi=dpi)
    return extract_stamp_from_image(img)


def create_excel_bytes(df: pd.DataFrame) -> bytes:
    path = Path(tempfile.gettempdir()) / "estamp_results.xlsx"
    df.to_excel(path, index=False)
    return path.read_bytes()


# ─── Session State Defaults ───────────────────────────────────────────────────
if "user" not in st.session_state:
    st.session_state["user"] = None
if "auth_mode" not in st.session_state:
    st.session_state["auth_mode"] = "hero"


# ═══════════════════════════════════════════════════════════════════════════════
# AUTH PAGE (INTERACTIVE SCATTERED PARTICLE HERO & DEDICATED AUTH PORTALS)
# ═══════════════════════════════════════════════════════════════════════════════

LOGO_CLEAN_FILE = Path("assets/logo_clean_b64.txt")
LOGO_CLEAN_B64 = LOGO_CLEAN_FILE.read_text().strip() if LOGO_CLEAN_FILE.exists() else ""

PARTICLE_HERO_HTML = """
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
    padding: 14px 40px;
    position: relative; z-index: 20;
  }
  #nav-btns { display: flex; align-items: center; gap: 10px; }
  .nav-btn {
    display: inline-flex; align-items: center; justify-content: center;
    text-decoration: none;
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
    align-items: center; justify-content: flex-start;
    padding: 0 24px 40px; gap: 0;
    margin-top: -10px;
  }
  #orb-wrap {
    position: relative; width: 100%; max-width: 1200px; height: 420px;
    display: flex; align-items: center; justify-content: center;
  }
  #sphereCanvas {
    position: absolute; top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    width: 860px; height: 430px; max-width: 96vw;
    pointer-events: none;
  }
  #hero-logo {
    position: relative; z-index: 5;
    width: min(580px, 80vw); display: block;
    filter: drop-shadow(0 0 22px rgba(150,90,245,0.42)) drop-shadow(0 0 64px rgba(120,60,230,0.30));
  }
  #hero-text { text-align: center; max-width: 780px; }
  #headline {
    font-size: clamp(26px, 3.2vw, 48px);
    font-weight: 800; color: #FFFFFF;
    line-height: 1.15; letter-spacing: -1px;
    margin-bottom: 8px;
  }
  #headline-gradient {
    background: linear-gradient(90deg, #38BDF8 0%, #818CF8 45%, #C084FC 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    display: block;
  }
  #subtext {
    font-size: 14.5px; font-weight: 400; color: #8FA3BF;
    line-height: 1.62; max-width: 550px;
    margin: 0 auto 20px;
  }
  #cta-btn {
    display: inline-flex; align-items: center; gap: 10px;
    text-decoration: none;
    padding: 13px 32px;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 60%, #A855F7 100%);
    border: none; border-radius: 999px; color: #FFFFFF;
    font-size: 14.5px; font-weight: 700; letter-spacing: 0.1px;
    cursor: pointer; box-shadow: 0 8px 28px rgba(139,92,246,0.48);
    transition: all 0.22s ease; font-family: 'Inter', sans-serif;
  }
  #cta-btn:hover { transform: translateY(-2px); box-shadow: 0 12px 36px rgba(139,92,246,0.62); }
  #cta-caption { margin-top: 11px; font-size: 12px; color: #475569; font-weight: 500; }
</style>
</head>
<body>
<canvas id="bgCanvas"></canvas>
<div id="page">
  <nav id="navbar">
    <div id="nav-btns">
      <a href="?auth=signin" target="_top" class="nav-btn nav-btn-outline" id="btn-signin">Sign In</a>
      <a href="?auth=signup" target="_top" class="nav-btn nav-btn-primary" id="btn-create">Create Account</a>
      <a href="?auth=admin" target="_top" class="nav-btn nav-btn-outline" id="btn-admin">Admin Portal</a>
    </div>
  </nav>

  <div id="hero-body">
    <div id="orb-wrap">
      <canvas id="sphereCanvas" width="1880" height="940"></canvas>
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
      <a href="?auth=signin" target="_top" id="cta-btn">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="16 16 12 12 8 16"></polyline>
          <line x1="12" y1="12" x2="12" y2="21"></line>
          <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"></path>
        </svg>
        Get Started Now <span>&#8594;</span>
      </a>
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
function nav(v) {
  try {
    if (window.parent && window.parent.document) {
      const btn = window.parent.document.querySelector('.st-key-hero_' + v + '_fallback button');
      if (btn) {
        btn.click();
        return;
      }
    }
  } catch(e) {}
  try {
    if (window.top) {
      window.top.location.search = '?auth=' + v;
      return;
    }
  } catch(e) {}
  try {
    if (window.parent) {
      window.parent.location.search = '?auth=' + v;
      return;
    }
  } catch(e) {}
  window.location.search = '?auth=' + v;
}
document.getElementById('btn-signin').onclick = function(e){ e.preventDefault(); nav('signin'); };
document.getElementById('btn-create').onclick = function(e){ e.preventDefault(); nav('signup'); };
document.getElementById('btn-admin').onclick  = function(e){ e.preventDefault(); nav('admin'); };
document.getElementById('cta-btn').onclick    = function(e){ e.preventDefault(); nav('signin'); };
</script>
</body>
</html>
"""

PARTICLE_HERO_HTML = PARTICLE_HERO_HTML.replace("__LOGO_B64__", LOGO_CLEAN_B64)


def render_auth_page():
    # Handle URL query parameter routing from the hero iframe navigation
    if "auth" in st.query_params:
        target_mode = st.query_params.get("auth")
        if target_mode in ("signin", "signup", "admin"):
            st.session_state["auth_mode"] = target_mode
        elif target_mode == "hero":
            st.session_state["auth_mode"] = "hero"
        try:
            st.query_params.clear()
        except Exception:
            pass

    mode = st.session_state.get("auth_mode", "hero")

    if mode == "hero":
        st.markdown(
            """
            <style>
                html, body, .stApp, .main, .block-container,
                [data-testid="stAppViewContainer"], [data-testid="stMainBlockContainer"],
                [data-testid="stMain"], section.main {
                    background: #03050F !important;
                    background-color: #03050F !important;
                    overflow: hidden !important;
                    padding: 0 !important; margin: 0 !important;
                    max-width: 100vw !important;
                    width: 100vw !important;
                    height: 100vh !important; max-height: 100vh !important;
                }
                header, [data-testid="stHeader"], [data-testid="stAppHeader"], .stAppHeader {
                    display: none !important;
                    height: 0px !important;
                    min-height: 0px !important;
                    max-height: 0px !important;
                    margin: 0 !important;
                    padding: 0 !important;
                    visibility: hidden !important;
                    opacity: 0 !important;
                }
                [data-testid="stCustomComponentV1"], iframe {
                    border: none !important;
                    margin: 0 !important;
                    padding: 0 !important;
                    display: block !important;
                    width: 100vw !important;
                    height: 100vh !important;
                    max-height: 100vh !important;
                }
                .st-key-hero_signin_fallback,
                .st-key-hero_signup_fallback,
                .st-key-hero_admin_fallback {
                    position: fixed !important;
                    top: -9999px !important;
                    left: -9999px !important;
                    opacity: 0 !important;
                    pointer-events: none !important;
                    height: 0 !important;
                    width: 0 !important;
                    overflow: hidden !important;
                }
                footer { display: none !important; }
                #MainMenu { display: none !important; }
                [data-testid="stToolbar"] { display: none !important; }
                [data-testid="stDecoration"] { display: none !important; }
                [data-testid="stStatusWidget"] { display: none !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )

        components.html(PARTICLE_HERO_HTML, height=860, scrolling=False)

        # Off-screen fallback Streamlit buttons for seamless parent-frame interaction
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

    else:
        # ── Dedicated Authentication Portal (Page 2) ───────────────────────────
        col_back, col_title, _ = st.columns([1.5, 4, 1.5])
        with col_back:
            if st.button("← Back to Home", key="back_home_btn", type="secondary"):
                try:
                    st.query_params.clear()
                except Exception:
                    pass
                st.session_state["auth_mode"] = "hero"
                st.rerun()

        st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)
        _, auth_col, _ = st.columns([1, 1.4, 1])

        with auth_col:
            # ── 1. USER SIGN IN ────────────────────────────────────────────────
            if mode == "signin":
                st.markdown(
                    """
                    <div style="text-align:center;margin-bottom:24px;">
                        <div style="width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,#4F46E5,#7C3AED);display:inline-flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 18px rgba(79,70,229,0.28);margin-bottom:12px;">
                            🔐
                        </div>
                        <h2 style="font-size:24px;font-weight:800;color:#0F172A;margin-bottom:4px;">Sign In to PrimeDocs</h2>
                        <p style="font-size:13.5px;color:#64748B;">Enter your credentials to access your certificate extraction workspace.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.form("user_login_form"):
                    username = st.text_input("Username", placeholder="Enter your username", key="u_login_user")
                    password = st.text_input("Password", type="password", placeholder="Enter your password", key="u_login_pass")
                    if st.form_submit_button("Sign In →", type="primary", use_container_width=True):
                        user, msg = database.authenticate_user(username, password)
                        if user:
                            st.session_state["user"] = user
                            st.session_state["main_nav_choice"] = "📄 Extract Certificates"
                            st.rerun()
                        else:
                            st.error(msg)

                col_s1, col_s2 = st.columns(2)
                with col_s1:
                    if st.button("Create Account", use_container_width=True, type="secondary"):
                        st.session_state["auth_mode"] = "signup"
                        st.rerun()
                with col_s2:
                    if st.button("Admin Portal", use_container_width=True, type="secondary"):
                        st.session_state["auth_mode"] = "admin"
                        st.rerun()

            # ── 2. CREATE ACCOUNT ──────────────────────────────────────────────
            elif mode == "signup":
                st.markdown(
                    """
                    <div style="text-align:center;margin-bottom:24px;">
                        <div style="width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,#4F46E5,#7C3AED);display:inline-flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 18px rgba(79,70,229,0.28);margin-bottom:12px;">
                            📝
                        </div>
                        <h2 style="font-size:24px;font-weight:800;color:#0F172A;margin-bottom:4px;">Create New Account</h2>
                        <p style="font-size:13.5px;color:#64748B;">Get started with lightning-fast e-stamp extraction.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.form("signup_form", clear_on_submit=True):
                    new_user = st.text_input("Choose Username", placeholder="Choose a username", key="reg_user")
                    new_pass = st.text_input("Choose Password", type="password", placeholder="Minimum 6 characters", help="Minimum 6 characters", key="reg_pass")
                    confirm  = st.text_input("Confirm Password", type="password", placeholder="Re-enter password", key="reg_confirm")
                    if st.form_submit_button("Create Account →", type="primary", use_container_width=True):
                        if new_pass != confirm:
                            st.error("Passwords do not match.")
                        else:
                            ok, msg = database.register_user(new_user, new_pass)
                            if ok:
                                st.success(msg + " You can now sign in.")
                            else:
                                st.error(msg)

                if st.button("Already have an account? Sign In", use_container_width=True, type="secondary"):
                    st.session_state["auth_mode"] = "signin"
                    st.rerun()

            # ── 3. ADMIN PORTAL ────────────────────────────────────────────────
            elif mode == "admin":
                st.markdown(
                    """
                    <div style="text-align:center;margin-bottom:24px;">
                        <div style="width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,#7C3AED,#A855F7);display:inline-flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 6px 18px rgba(124,58,237,0.28);margin-bottom:12px;">
                            🛡️
                        </div>
                        <h2 style="font-size:24px;font-weight:800;color:#0F172A;margin-bottom:4px;">Admin Portal</h2>
                        <p style="font-size:13.5px;color:#64748B;">Platform management, audit records, and security analytics.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                sub_admin_login, sub_admin_reg = st.tabs(["🔑 Admin Sign In", "👑 Register Admin"])

                with sub_admin_login:
                    with st.form("admin_login_form"):
                        admin_user = st.text_input("Admin Username", placeholder="Enter admin username", key="a_login_user")
                        admin_pass = st.text_input("Admin Password", type="password", placeholder="Enter admin password", key="a_login_pass")
                        if st.form_submit_button("Sign In as Administrator →", type="primary", use_container_width=True):
                            user, msg = database.authenticate_user(admin_user, admin_pass)
                            if user:
                                if user.get("is_admin"):
                                    st.session_state["user"] = user
                                    st.session_state["main_nav_choice"] = "🛡️ Admin Dashboard"
                                    st.rerun()
                                else:
                                    st.error("This account does not have administrator privileges.")
                            else:
                                st.error(msg)

                with sub_admin_reg:
                    with st.form("admin_reg_form", clear_on_submit=True):
                        new_a_user = st.text_input("Admin Username", placeholder="Choose admin username", key="new_a_user")
                        new_a_pass = st.text_input("Admin Password", type="password", placeholder="Minimum 6 characters", key="new_a_pass")
                        confirm_a_pass = st.text_input("Confirm Admin Password", type="password", placeholder="Re-enter admin password", key="confirm_a_pass")
                        if st.form_submit_button("Create Administrator Account →", type="primary", use_container_width=True):
                            if new_a_pass != confirm_a_pass:
                                st.error("Passwords do not match.")
                            else:
                                ok, msg = database.register_admin_account(new_a_user, new_a_pass)
                                if ok:
                                    st.success(msg)
                                else:
                                    st.error(msg)

                st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
                if st.button("Switch to Standard User Login", use_container_width=True, type="secondary"):
                    st.session_state["auth_mode"] = "signin"
                    st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR (authenticated)
# ═══════════════════════════════════════════════════════════════════════════════

def render_sidebar(user: dict) -> tuple:
    with st.sidebar:
        # App Branding Header
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:20px;padding:2px 4px;">
                <div style="width:38px;height:38px;border-radius:10px;background:linear-gradient(135deg,#6366F1,#8B5CF6);display:flex;align-items:center;justify-content:center;font-size:20px;box-shadow:0 4px 14px rgba(99,102,241,0.35);">
                    📄
                </div>
                <div>
                    <div class="brand-title" style="font-size:15px;font-weight:700;line-height:1.2;">e-Stamp Extractor</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Profile Card
        initial = user['username'][:1].upper() if user.get('username') else 'U'
        role_label = "Platform Administrator" if user.get("is_admin") else "Standard User"
        role_badge = "🛡️ Admin" if user.get("is_admin") else "👤 User"
        badge_bg = "#EDE9FE" if user.get("is_admin") else "#EFF6FF"
        badge_color = "#6D28D9" if user.get("is_admin") else "#2563EB"
        badge_border = "#DDD6FE" if user.get("is_admin") else "#BFDBFE"

        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:14px;padding:8px 4px;margin-bottom:12px;">
                <div style="width:44px;height:44px;border-radius:50%;background:linear-gradient(135deg, #4F46E5, #7C3AED);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px;color:#FFFFFF;box-shadow:0 4px 14px rgba(79,70,229,0.28);">
                    {initial}
                </div>
                <div>
                    <div class="user-name-title" style="font-weight:700;font-size:15px;color:#0F172A;">{user['username']}</div>
                    <div style="font-size:11px;font-weight:700;color:{badge_color};background:{badge_bg};padding:3px 10px;border-radius:6px;display:inline-block;margin-top:3px;border:1px solid {badge_border};">{role_badge}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("🚪 Log Out", use_container_width=True, type="secondary"):
            for key in ["user", "results", "main_nav_choice"]:
                st.session_state.pop(key, None)
            st.rerun()

        st.markdown('<div style="font-size:11px;font-weight:700;color:#64748B;letter-spacing:1px;margin-top:20px;margin-bottom:8px;">MAIN NAVIGATION</div>', unsafe_allow_html=True)

        # Navigation
        if user.get("is_admin"):
            pages = ["🛡️ Admin Dashboard", "📄 Extract Certificates", "🕒 Extraction History"]
        else:
            pages = ["📄 Extract Certificates", "🕒 Extraction History"]

        if st.session_state.get("main_nav_choice") not in pages:
            st.session_state["main_nav_choice"] = pages[0]

        choice = st.radio("MAIN NAVIGATION", pages, key="main_nav_choice", label_visibility="collapsed")

        # Account Settings
        with st.expander("⚙️ Account Settings"):
            st.caption("Manage your account data and privacy.")
            if st.button("🗑️ Delete My Account", key="self_delete_btn", type="secondary", use_container_width=True):
                ok, msg = database.delete_own_account(user["id"])
                if ok:
                    for k in ["user", "results", "main_nav_choice"]:
                        st.session_state.pop(k, None)
                    st.rerun()
                else:
                    st.error(msg)

        st.markdown('<div style="font-size:11px;font-weight:700;color:#64748B;letter-spacing:1px;margin-top:20px;margin-bottom:8px;">OCR ENGINE SETTINGS</div>', unsafe_allow_html=True)
        dpi = st.slider("Render DPI", 100, 300, 150, 10,
                        help="Lower (130–160) = 3x faster extraction for large booklets. Higher = better on faint scans.")
        conf_threshold = st.slider("Min. Confidence Filter (%)", 0, 100, 0, 5,
                                   help="Filter results table by minimum confidence score.")
        return choice, dpi, conf_threshold


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: EXTRACT CERTIFICATES
# ═══════════════════════════════════════════════════════════════════════════════

def render_extract_page(user: dict, dpi: int, conf_threshold: int):
    # Top Header matching inspiration UI
    st.markdown(
        """
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
            <div style="display:flex;align-items:center;gap:16px;">
                <div style="width:48px;height:48px;border-radius:14px;background:linear-gradient(135deg,#EEF2FF,#FAF5FF);border:1px solid #C7D2FE;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 4px 14px rgba(99,102,241,0.12);">
                    📄
                </div>
                <div>
                    <h1 class="page-title" style="font-size:26px;font-weight:800;margin:0;letter-spacing:-0.5px;">Extract Certificates</h1>
                    <p class="page-subtitle" style="font-size:14px;margin:3px 0 0 0;">Upload All-India e-Stamps or physical stamp papers (PDF & Images: PNG, JPG, TIFF, WEBP).</p>
                </div>
            </div>
            <div>
                <div class="meta-pill" style="display:inline-flex;align-items:center;gap:8px;padding:8px 18px;border-radius:24px;font-size:13px;font-weight:600;">
                    <span>⚡</span> Auto-Saving Enabled
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Upload e-Stamp / Stamp Paper (PDF, PNG, JPG, JPEG, JFIF, TIFF, WEBP, BMP)",
        type=["pdf", "png", "jpg", "jpeg", "jfif", "tiff", "tif", "webp", "bmp"],
        label_visibility="collapsed"
    )

    # Auto-clear previous results when a new file is uploaded or uploader is cleared
    current_file_id = f"{uploaded.name}_{uploaded.size}" if uploaded else None
    if st.session_state.get("active_uploaded_file_id") != current_file_id:
        st.session_state.pop("results", None)
        st.session_state["active_uploaded_file_id"] = current_file_id

    if uploaded:
        ext = Path(uploaded.name).suffix.lower()
        is_pdf = ext == ".pdf"
        
        if is_pdf:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
                f.write(uploaded.getbuffer())
                pdf_path = f.name
            doc = fitz.open(pdf_path)
            total = len(doc)
            st.info(f"📂 **{uploaded.name}** (PDF) · {total} page(s) ready for extraction.")
        else:
            doc = None
            total = 1
            st.info(f"🖼️ **{uploaded.name}** (Image) ready for extraction.")

        if st.button("▶ Start High-Precision Extraction", type="primary", use_container_width=True):
            results  = []
            progress = st.progress(0, text="Initializing OCR Engine…")
            status   = st.empty()

            if is_pdf:
                # ── Fast Pass 0: Instant Digital Text Pre-scan (<1ms/page) ──
                temp_results = {}
                pages_needing_ocr = []
                for p_idx in range(total):
                    try:
                        page = doc[p_idx]
                        pdf_text = page.get_text("text")
                        if pdf_text and len(pdf_text.strip()) > 10:
                            cert, st_name, method = find_stamp_identifier(pdf_text)
                            if cert:
                                temp_results[p_idx] = {
                                    "Page":               p_idx + 1,
                                    "Certificate Number": cert,
                                    "State":              st_name or "—",
                                    "Confidence":         99.0,
                                    "Method":             f"native-pdf-{method}",
                                    "Status":             "FOUND",
                                }
                                continue
                    except Exception:
                        pass
                    pages_needing_ocr.append(p_idx)

                digital_found = len(temp_results)
                if digital_found > 0:
                    status.info(f"⚡ Instantly extracted **{digital_found}** digital pages via native text layer! OCR processing remaining **{len(pages_needing_ocr)}** pages…")

                # ── Fast Pass 1: Multi-threaded OCR for Scanned Pages Only ──
                if pages_needing_ocr:
                    def _process_page_worker(p_idx, pdf_path_str, render_dpi):
                        try:
                            local_doc = fitz.open(pdf_path_str)
                            page = local_doc[p_idx]
                            cert, st_name, method, conf = extract_certificate_from_page(page, dpi=render_dpi)
                            local_doc.close()
                            return p_idx, {
                                "Page":               p_idx + 1,
                                "Certificate Number": cert or "",
                                "State":              st_name or "—",
                                "Confidence":         round(conf * 100, 1),
                                "Method":             method,
                                "Status":             "FOUND" if cert and conf >= .90
                                                      else ("REVIEW" if cert else "NOT FOUND"),
                            }
                        except Exception as e:
                            return p_idx, {
                                "Page": p_idx + 1, "Certificate Number": "",
                                "State": "—",
                                "Confidence": 0, "Method": "error",
                                "Status": f"ERROR: {e}",
                            }

                    # Scale workers dynamically up to CPU count (max 8-10 workers for 200-page booklets)
                    cpu_cores = os.cpu_count() or 4
                    workers = min(max(4, cpu_cores), 10, len(pages_needing_ocr))
                    status.write(f"⚡ Processing **{len(pages_needing_ocr)}** scanned pages across **{workers}** parallel OCR workers (DPI: {dpi})…")

                    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
                        futures = {
                            executor.submit(_process_page_worker, i, pdf_path, dpi): i
                            for i in pages_needing_ocr
                        }
                        completed = digital_found
                        for future in concurrent.futures.as_completed(futures):
                            completed += 1
                            p_idx, page_res = future.result()
                            temp_results[p_idx] = page_res
                            progress.progress(completed / total, text=f"Extracted {completed} of {total} page(s)")
                else:
                    progress.progress(1.0, text=f"Extracted all {total} page(s) instantly!")

                results = [temp_results[i] for i in range(total)]
            else:
                status.write(f"⏳ Processing image **{uploaded.name}**…")
                try:
                    raw_bytes = bytes(uploaded.getbuffer())
                    try:
                        img = normalize_uploaded_image(raw_bytes)  # Pillow pass
                    except Exception:
                        img = None
                    if img is None:
                        img = cv2.imdecode(np.frombuffer(raw_bytes, np.uint8), cv2.IMREAD_COLOR)
                    if img is None:
                        raise ValueError("Failed to decode image buffer.")
                    cert, st_name, method, conf = extract_stamp_from_image(img)
                    results.append({
                        "Page":               1,
                        "Certificate Number": cert or "",
                        "State":              st_name or "—",
                        "Confidence":         round(conf * 100, 1),
                        "Method":             method,
                        "Status":             "FOUND" if cert and conf >= .90
                                              else ("REVIEW" if cert else "NOT FOUND"),
                    })
                except Exception as e:
                    results.append({
                        "Page": 1, "Certificate Number": "",
                        "State": "—",
                        "Confidence": 0, "Method": "error",
                        "Status": f"ERROR: {e}",
                    })
                progress.progress(1.0, text="Completed Extraction")

            # Duplicate detection
            results = database.detect_duplicates(results)

            # Save to DB
            job_id = database.save_extraction_job(
                user_id=user["id"], filename=uploaded.name,
                total_pages=total, records=results,
            )
            st.session_state["results"] = results
            msg = f"✅ Extraction complete! Saved as **Job #{job_id}** in your history." if job_id else "✅ Extraction complete."
            status.success(msg)

    # ── Results Display (Only for currently active uploaded file) ─────────────
    if uploaded and "results" in st.session_state:
        results = st.session_state["results"]
        df      = pd.DataFrame(results)

        # Confidence filter
        if conf_threshold > 0:
            df = df[df["Confidence"] >= conf_threshold]

        st.divider()

        # Summary metrics
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📋 Total Pages",        len(df))
        c2.metric("✅ Found (High Conf.)",  int((df["Status"] == "FOUND").sum()))
        c3.metric("🔁 Duplicates",         int((df["Status"] == "DUPLICATE").sum()))
        c4.metric("⚠️ Review / Not Found", int(df["Status"].isin(["REVIEW", "NOT FOUND"]).sum()))

        # Status distribution mini chart
        status_counts = df["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        color_map = {
            "FOUND": "#22C55E", "DUPLICATE": "#F97316",
            "REVIEW": "#EAB308", "NOT FOUND": "#EF4444", "ERROR": "#64748B",
        }
        fig_pie = px.pie(
            status_counts, names="Status", values="Count",
            color="Status", color_discrete_map=color_map,
            title="Extraction Status Breakdown",
            hole=0.45,
        )
        chart_font_color = "#334155"
        fig_pie.update_layout(
            height=280,
            margin=dict(t=40, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color=chart_font_color),
        )
        st.plotly_chart(fig_pie, use_container_width=True)

        # Results table
        st.dataframe(df, use_container_width=True, hide_index=True,
                     column_config={
                         "Confidence": st.column_config.ProgressColumn(
                             "Confidence (%)", min_value=0, max_value=100, format="%.1f%%"),
                     })

        # Downloads
        csv_bytes  = df.to_csv(index=False).encode()
        xlsx_bytes = create_excel_bytes(df)

        d1, d2 = st.columns(2)
        d1.download_button("⬇ Download Excel (.xlsx)", xlsx_bytes,
                           "estamp_results.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           type="primary", use_container_width=True)
        d2.download_button("⬇ Download CSV (.csv)", csv_bytes,
                           "estamp_results.csv", "text/csv",
                           type="secondary", use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: EXTRACTION HISTORY
# ═══════════════════════════════════════════════════════════════════════════════

def render_history_page(user: dict):
    st.markdown(
        f"""
        <div style="margin-bottom:16px;">
            <h1 class="page-title" style="font-size:28px;font-weight:800;margin-bottom:4px;">🕒 My Extraction History</h1>
            <p class="page-subtitle" style="font-size:14px;margin:0;">All past extractions saved permanently for <b style="color:#6366F1;">{user['username']}</b>.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Master Export for current user
    master_certs = database.get_all_certificates_master(user_id=user["id"])
    if master_certs:
        master_df = pd.DataFrame(master_certs)
        col_m1, col_m2 = st.columns(2)
        col_m1.download_button(
            f"⬇ Export All My Certificates (Excel — {len(master_certs)} Total)",
            create_excel_bytes(master_df),
            f"my_all_certificates_{user['username']}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="export_my_master_xl",
            type="primary",
            use_container_width=True
        )
        col_m2.download_button(
            f"⬇ Export All My Certificates (CSV — {len(master_certs)} Total)",
            master_df.to_csv(index=False).encode("utf-8"),
            f"my_all_certificates_{user['username']}.csv",
            "text/csv",
            key="export_my_master_csv",
            type="secondary",
            use_container_width=True
        )
        st.divider()

    search = st.text_input("🔍 Search history by filename", placeholder="e.g. lease_agreement.pdf")
    history = database.get_user_history(user["id"], search=search)

    if not history:
        st.info("ℹ️ No extraction history found for this account yet. Go to **📄 Extract Certificates**, upload a PDF, and run extraction to build your history!")
        return

    st.subheader(f"Saved Jobs ({len(history)})")

    for job in history:
        with st.expander(
            f"📁 **{job['filename']}** · {job['found_count']} certs found · "
            f"{job['total_pages']} pages · {job['created_at']} UTC"
        ):
            col_view, col_del = st.columns([5, 1])

            with col_view:
                items = database.get_job_details(job["id"], user["id"])
                if items:
                    item_df = pd.DataFrame(items)
                    st.dataframe(item_df, use_container_width=True, hide_index=True,
                                 column_config={
                                     "Confidence": st.column_config.ProgressColumn(
                                         "Confidence (%)", min_value=0, max_value=100,
                                         format="%.1f%%"),
                                 })
                    csv_b  = item_df.to_csv(index=False).encode()
                    xlsx_b = create_excel_bytes(item_df)
                    b1, b2 = st.columns(2)
                    b1.download_button(
                        "⬇ Re-Download Excel", xlsx_b,
                        f"job_{job['id']}.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key=f"xl_{job['id']}",
                        use_container_width=True
                    )
                    b2.download_button(
                        "⬇ Re-Download CSV", csv_b,
                        f"job_{job['id']}.csv", "text/csv",
                        key=f"csv_{job['id']}",
                        use_container_width=True
                    )

            with col_del:
                if st.button("🗑️ Delete Job", key=f"del_{job['id']}", type="secondary", use_container_width=True):
                    ok, msg = database.delete_extraction_job(job["id"], user["id"])
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════

def render_admin_dashboard(admin: dict):
    # Modern Top Header with Real-Time Session Indicator
    now_str = datetime.now().strftime("%b %d, %Y · %I:%M:%S %p")
    chart_font_color = "#334155"
    st.markdown(
        f"""
        <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:20px;">
            <div>
                <h1 class="page-title" style="font-size:30px;font-weight:800;margin-bottom:4px;letter-spacing:-0.5px;">🛡️ Admin Dashboard</h1>
                <p class="page-subtitle" style="font-size:14px;margin:0;">Platform-wide analytics, user governance, and security controls.</p>
            </div>
            <div class="meta-pill" style="text-align:right;padding:8px 16px;border-radius:12px;font-size:13px;font-weight:500;">
                📅 <span>{now_str}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Modern Stat Cards ──────────────────────────────────────────────────────
    stats = database.get_platform_stats()

    s1, s2, s3, s4, s5, s6 = st.columns(6)

    with s1:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon" style="background:#F5F3FF;color:#7C3AED;">👥</div>
                <div class="stat-title">Total Users</div>
                <div class="stat-value">{stats['total_users']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with s2:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon" style="background:#F0FDF4;color:#16A34A;">✅</div>
                <div class="stat-title">Active Users</div>
                <div class="stat-value">{stats['active_users']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with s3:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon" style="background:#FEF3C7;color:#D97706;">🔒</div>
                <div class="stat-title">Locked</div>
                <div class="stat-value">{stats['locked_users']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with s4:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon" style="background:#EFF6FF;color:#2563EB;">📦</div>
                <div class="stat-title">Total Jobs</div>
                <div class="stat-value">{stats['total_jobs']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with s5:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon" style="background:#FFF1F2;color:#E11D48;">📄</div>
                <div class="stat-title">Pages Read</div>
                <div class="stat-value">{stats['total_pages']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with s6:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-icon" style="background:#EEF2FF;color:#4F46E5;">🏆</div>
                <div class="stat-title">Certs Found</div>
                <div class="stat-value">{stats['total_certs_found']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

    # ── Admin Tabs for Instant Rendering and No UI Freezing ───────────────────
    tab_analytics, tab_users, tab_audit, tab_db, tab_security = st.tabs([
        "📊 Analytics & Master Export",
        "👥 User Governance",
        "📋 Audit & Activity Logs",
        "🗄️ Database Explorer",
        "🔑 Platform Security",
    ])

    # ── TAB 1: Analytics & Master Export ──────────────────────────────────────
    with tab_analytics:
        # Platform Master Export
        all_master_certs = database.get_all_certificates_master(user_id=None)
        st.markdown(
            f"""
            <div class="glass-card" style="margin-bottom:16px;margin-top:8px;">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
                    <div>
                        <h3 class="page-title" style="font-size:18px;font-weight:700;margin:0 0 4px 0;">📦 Platform Master Export (All Certificates Till Date)</h3>
                        <p class="page-subtitle" style="font-size:13px;margin:0;">Download all certificates extracted across the entire platform by all users and admins in one master dataset.</p>
                    </div>
                    <span class="badge badge-found" style="font-size:13px;padding:6px 12px;">{len(all_master_certs)} Certificates in Database</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if all_master_certs:
            all_master_df = pd.DataFrame(all_master_certs)
            m1, m2 = st.columns(2)
            m1.download_button(
                f"⬇ Download Master Excel ({len(all_master_certs)} Total Certificates)",
                create_excel_bytes(all_master_df),
                "platform_all_certificates_master.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="admin_master_xl",
                type="primary",
                use_container_width=True
            )
            m2.download_button(
                f"⬇ Download Master CSV ({len(all_master_certs)} Total Certificates)",
                all_master_df.to_csv(index=False).encode("utf-8"),
                "platform_all_certificates_master.csv",
                "text/csv",
                key="admin_master_csv",
                type="secondary",
                use_container_width=True
            )
        else:
            st.info("ℹ️ No certificates extracted yet on the platform. Once users process PDFs, you can export the full dataset here.")

        st.divider()

        # Charts
        col_trend, col_top = st.columns([3, 2])

        with col_trend:
            trend = database.get_daily_extraction_trend(days=30)
            if trend:
                trend_df = pd.DataFrame(trend)
                fig_trend = go.Figure()
                fig_trend.add_trace(go.Scatter(
                    x=trend_df["date"], y=trend_df["jobs"],
                    name="Jobs Processed", mode="lines+markers",
                    line=dict(color="#6366F1", width=3),
                    marker=dict(size=6, color="#818CF8"),
                ))
                fig_trend.add_trace(go.Scatter(
                    x=trend_df["date"], y=trend_df["certs"],
                    name="Certs Found", mode="lines+markers",
                    line=dict(color="#22C55E", width=3),
                    marker=dict(size=6, color="#4ADE80"),
                ))
                fig_trend.update_layout(
                    title="📈 Extraction Trends (Last 30 Days)",
                    xaxis_title="Date", yaxis_title="Count",
                    height=320, margin=dict(t=50, b=30, l=30, r=10),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=chart_font_color),
                    legend=dict(orientation="h", y=-0.25),
                )
                st.plotly_chart(fig_trend, use_container_width=True)
            else:
                st.info("📊 **Extraction Trends**: No extraction data yet to display trend chart. Data will appear here once certificates are processed.")

        with col_top:
            top_users = database.get_top_users(10)
            active_top_users = [u for u in top_users if u["certs"] > 0]
            if active_top_users:
                top_df = pd.DataFrame(active_top_users)
                fig_bar = px.bar(
                    top_df, x="certs", y="username",
                    orientation="h", text="certs",
                    color="certs", color_continuous_scale="Purples",
                    title="🏆 Top Users Leaderboard",
                    labels={"certs": "Certificates", "username": "User"},
                )
                fig_bar.update_layout(
                    height=320, margin=dict(t=50, b=30, l=30, r=10),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=chart_font_color),
                    coloraxis_showscale=False, yaxis=dict(categoryorder="total ascending"),
                    xaxis=dict(rangemode="nonnegative"),
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("🏆 **Top Users Leaderboard**: No certificates have been extracted yet. As users upload PDFs, their ranking and volume bars will appear here in real-time!")

    # ── TAB 2: User Governance ────────────────────────────────────────────────
    with tab_users:
        st.subheader("👥 User Management & Access Control")
        all_users = database.get_all_users_admin()

        for u in all_users:
            if u["id"] == admin["id"]:
                continue  # Skip self

            tags = []
            if u["is_admin"]:      tags.append("🛡️ Admin")
            if not u["is_active"]: tags.append("🚫 Deactivated")
            if u["locked"]:        tags.append("🔒 Locked")
            tag_str = " · ".join(tags) if tags else "✅ Active"

            with st.expander(f"👤 **{u['username']}** — {tag_str} · {u['jobs']} jobs · {u['certs_found']} certs"):
                i1, i2, i3, i4 = st.columns(4)
                i1.metric("Total Logins",     u["login_count"])
                i2.metric("Last Login",       u["last_login"])
                i3.metric("Jobs Run",         u["jobs"])
                i4.metric("Certs Extracted",  u["certs_found"])

                st.caption(f"Registered: {u['registered']} UTC")

                btn1, btn2, btn3, btn4 = st.columns([1.2, 1, 1.3, 1.3])
                # Activate / Deactivate
                active_label = "🚫 Deactivate" if u["is_active"] else "✅ Activate"
                if not u["is_admin"] and btn1.button(active_label, key=f"toggle_{u['id']}"):
                    ok, msg = database.toggle_user_active(admin["id"], u["id"])
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()

                # Unlock
                if u["locked"] and btn2.button("🔓 Unlock", key=f"unlock_{u['id']}"):
                    ok, msg = database.unlock_user(admin["id"], u["id"])
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()

                # Promote / Demote Admin
                admin_btn_label = "👑 Revoke Admin" if u["is_admin"] else "🛡️ Make Admin"
                if btn3.button(admin_btn_label, key=f"admin_toggle_{u['id']}"):
                    ok, msg = database.toggle_admin_role(admin["id"], u["id"])
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()

                # Permanently Delete Account
                if not u["is_admin"] and btn4.button("🗑️ Delete User", key=f"delete_user_{u['id']}", type="secondary"):
                    ok, msg = database.delete_user_by_admin(admin["id"], u["id"])
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()

    # ── TAB 3: Audit & Activity Logs ──────────────────────────────────────────
    with tab_audit:
        st.subheader("🕒 Recent Platform Activity")
        activity = database.get_recent_activity(20)
        if activity:
            act_df = pd.DataFrame(activity)
            st.dataframe(act_df, use_container_width=True, hide_index=True)
        else:
            st.info("No activity yet.")

        st.divider()

        st.subheader("📋 Admin Audit Log")
        audit = database.get_audit_log(50)
        if audit:
            st.dataframe(pd.DataFrame(audit), use_container_width=True, hide_index=True)
            if st.button("🧹 Clear Audit Log", key="clear_audit_btn", type="secondary"):
                ok, msg = database.clear_audit_log(admin["id"])
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
                st.rerun()
        else:
            st.info("No admin actions recorded yet.")

    # ── TAB 4: Database Explorer ──────────────────────────────────────────────
    with tab_db:
        st.subheader("🗄️ Direct Database Explorer & Record Deleter")
        st.caption("Inspect raw database tables directly and delete any unwanted rows/records on demand.")

        table_choice = st.selectbox(
            "Select Table to Inspect",
            ["users", "extraction_history", "extraction_items", "audit_log", "platform_settings"],
            key="raw_table_select"
        )

        records = database.get_table_records(table_choice)
        if records:
            rec_df = pd.DataFrame(records)
            st.write(f"**Total Records in `{table_choice}`:** {len(records)}")
            st.dataframe(rec_df, use_container_width=True, hide_index=True)

            # Direct row delete tool
            col_del_id, col_del_btn = st.columns([3, 1])
            with col_del_id:
                row_to_del = st.number_input(
                    f"Enter Record ID to Delete from `{table_choice}`",
                    min_value=1,
                    step=1,
                    key=f"del_id_input_{table_choice}"
                )
            with col_del_btn:
                st.write("")
                st.write("")
                if st.button(f"🗑️ Delete ID #{int(row_to_del)}", key=f"btn_del_row_{table_choice}", type="secondary"):
                    ok, msg = database.delete_table_record(table_choice, int(row_to_del))
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.rerun()

            # Download table as CSV
            csv_table = rec_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                f"⬇ Export `{table_choice}` Table as CSV",
                csv_table,
                f"{table_choice}_export.csv",
                "text/csv",
                key=f"export_{table_choice}"
            )
        else:
            st.info(f"The table `{table_choice}` is currently empty.")

    # ── TAB 5: Platform Security ──────────────────────────────────────────────
    with tab_security:
        st.subheader("🔑 Master Setup Secret Key Management")
        st.caption("Change the confidential Master Secret Key used for registering new Administrators.")
        with st.form("change_key_form"):
            old_k = st.text_input("Current Master Secret Key", type="password")
            new_k = st.text_input("New Master Secret Key", type="password", help="Minimum 6 characters")
            conf_new_k = st.text_input("Confirm New Master Secret Key", type="password")
            if st.form_submit_button("Update Master Secret Key", type="primary"):
                if new_k != conf_new_k:
                    st.error("New secret keys do not match.")
                else:
                    ok, msg = database.change_setup_key(admin["id"], old_k, new_k)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

user = st.session_state.get("user")

if not user:
    render_auth_page()
else:
    choice, dpi, conf_threshold = render_sidebar(user)

    if choice == "🛡️ Admin Dashboard" and user.get("is_admin"):
        render_admin_dashboard(user)
    elif choice == "🕒 Extraction History":
        render_history_page(user)
    else:
        render_extract_page(user, dpi, conf_threshold)
