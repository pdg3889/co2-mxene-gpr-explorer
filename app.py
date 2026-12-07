# ============================================================
# app.py
# CO₂ 포집 소재 탐색 웹 서비스 (Streamlit)
# ============================================================
# 스타일: 프리미엄 다크 사이언티스트 SaaS (랜딩페이지 연동)
# ============================================================

import json
import os
import io
import datetime
import model
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

# 랜딩페이지 함수 임포트
from landing import (
    inject_css as landing_inject_css,
    render_header as landing_render_header,
    render_hero as landing_render_hero,
    render_problem_solution as landing_render_problem_solution,
    render_features as landing_render_features,
    render_how_it_works as landing_render_how_it_works,
    render_expected_value as landing_render_expected_value,
    render_final_cta as landing_render_final_cta,
    render_footer as landing_render_footer,
)


# ============================================================
# 0. 페이지 설정 & 컬러
# ============================================================

st.set_page_config(
    page_title="REACT — CO₂ MXene 탐색기",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 컬러 (landing.py와 동일)
C_BG           = "#031A17"
C_BG_SECTION   = "#08251F"
C_CARD         = "#0D2924"
C_PRIMARY      = "#1D3D36"
C_PRIMARY_MED  = "#264D3F"
C_EMERALD      = "#B5F36D"
C_EMERALD_SOFT = "rgba(181, 243, 109, 0.12)"
C_ACCENT       = "#7BC6A0"
C_TEXT         = "#F4F7F4"
C_TEXT_SEC     = "#AABAB3"
C_BORDER       = "rgba(120, 210, 160, 0.2)"
BRAND = "REACT"

# ============================================================
# CSS Injection — 랜딩페이지와 동일한 프리미엄 다크 테마
# ============================================================

def inject_dashboard_css():
    st.markdown(f"""
    <style>
    /* === 전역 오버라이드: 바탕색 따라 글자색 자동 조절 === */
    #root, .stApp, .stAppViewContainer, .appview-container, .main, html, body {{
        background: {C_BG} !important;
        background-color: {C_BG} !important;
        color: {C_TEXT} !important;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    }}
    .stMarkdown, .st-emotion-cache-1v0fnbn, .element-container {{
        background: transparent !important;
    }}
    /* 일반 콘텐츠는 부모 배경 따라 자동 조절 (inherit) */
    div, p, span, li, td, th, h1, h2, h3, h4, h5, h6 {{
        color: inherit !important;
    }}
    /* 카드/패널류는 배경색이 밝으면 글자 검정, 어두우면 글자 흰색 — inherit로 자동 */
    .stCard, .stDataFrame, .stTable, .stMetric, .stAlert, .stInfo, .stSuccess, .stWarning, .stError {{
        color: inherit !important;
    }}
    /* 모든 input, label, select 텍스트 흰색 강제 (메인 콘텐츠) */
    input, select, textarea, label, .stTextInput, .stNumberInput, .stSelectbox, .stRadio, .stSlider {{
        color: {C_TEXT} !important;
    }}
    input::placeholder, textarea::placeholder {{
        color: {C_TEXT_SEC} !important;
    }}
    /* Styled components */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div > div,
    .stRadio > label,
    .stCheckbox > label,
    .stSlider > div > div > div > div > div {{
        color: {C_TEXT} !important;
    }}
    /* 데이터프레임, 메트릭, 테이블 텍스트 */
    .stDataFrame, .stTable, .stMetric, .stDataframeElement {{
        color: {C_TEXT} !important;
    }}
    .stDataFrame div, .stTable div {{
        color: {C_TEXT} !important;
    }}
    th, td {{
        color: {C_TEXT} !important;
    }}
    /* 경고/정보 박스 텍스트 */
    .stAlert, .stInfo, .stSuccess, .stWarning, .stError {{
        color: {C_TEXT_SEC} !important;
    }}
    .stAlert p, .stInfo p, .stSuccess p, .stWarning p, .stError p {{
        color: {C_TEXT_SEC} !important;
    }}

    /* === 스크롤바 === */
    ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
    ::-webkit-scrollbar-track {{ background: {C_BG} !important; }}
    ::-webkit-scrollbar-thumb {{ background: {C_PRIMARY} !important; border-radius: 4px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: {C_PRIMARY_MED} !important; }}

    /* === 사이드바 === */
    section.main .stSidebar .sidebar-content {{
        background: {C_BG_SECTION} !important;
        border-right: 1px solid {C_BORDER} !important;
    }}
    .stSidebar .st-emotion-cache-1w0blyl {{
        background: {C_BG_SECTION} !important;
    }}
    .stSidebar h1, .stSidebar h2, .stSidebar h3, .stSidebar h4 {{
        color: {C_EMERALD} !important;
        font-weight: 700 !important;
    }}
    .stSidebar .stMarkdown {{
        color: {C_TEXT_SEC} !important;
    }}
    .stSidebar .st-emotion-cache-1qg01th {{
        border-color: {C_BORDER} !important;
    }}
    .stSidebar .stRadio > label {{
        color: {C_TEXT} !important;
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
        margin-bottom: 0.4rem !important;
        background: rgba(29,61,54,0.95) !important;
        border: 1px solid rgba(181,243,109,0.4) !important;
        backdrop-filter: blur(2px) !important;
    }}
    .stSidebar .stRadio > label:hover {{
        background: rgba(29,61,54,1) !important;
        border-color: rgba(181,243,109,0.6) !important;
    }}
    .stSidebar .stRadio > label:has(input:checked) {{
        background: rgba(181,243,109,0.25) !important;
        border-color: {C_EMERALD} !important;
        color: {C_EMERALD} !important;
        font-weight: 600 !important;
    }}
    .stSidebar .stButton > button {{
        background: {C_PRIMARY} !important;
        color: {C_TEXT} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
    }}
    .stSidebar .stButton > button:hover {{
        background: {C_PRIMARY_MED} !important;
        border-color: {C_EMERALD} !important;
    }}
    .stSidebar .stSlider {{
        background: {C_PRIMARY} !important;
    }}
    .stSidebar .stNumberInput > div > div > input {{
        background: {C_PRIMARY} !important;
        color: {C_TEXT} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 6px !important;
    }}

    /* === 메트릭 카드 === */
    .stMetric {{
        background: {C_CARD} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        color: {C_TEXT} !important;
    }}
    .stMetric > div > div:nth-child(1) {{
        color: {C_TEXT_SEC} !important;
        font-size: 0.85rem !important;
    }}
    .stMetric > div > div:nth-child(2) {{
        color: {C_EMERALD} !important;
        font-size: 1.8rem !important;
        font-weight: 800 !important;
    }}

    /* === 데이터프레임 === */
    .stDataFrame {{
        background: {C_CARD} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 12px !important;
        color: {C_TEXT} !important;
    }}
    .stDataFrame ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    .stDataFrame ::-webkit-scrollbar-track {{ background: {C_PRIMARY} !important; }}
    .stDataFrame ::-webkit-scrollbar-thumb {{ background: {C_PRIMARY_MED} !important; border-radius: 3px; }}

    /* === 탭 === */
    .stTabs {{
        border-bottom: 1px solid {C_BORDER} !important;
    }}
    .stTabs > button {{
        background: {C_PRIMARY} !important;
        color: {C_TEXT_SEC} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 600 !important;
    }}
    .stTabs > button:hover {{
        background: {C_PRIMARY_MED} !important;
        color: {C_TEXT} !important;
    }}
    .stTabs > button.active {{
        background: {C_PRIMARY} !important;
        color: {C_EMERALD} !important;
        border-color: {C_EMERALD} !important;
    }}

    /* === 버튼 === */
    .stButton > button {{
        background: {C_PRIMARY} !important;
        color: {C_TEXT} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 10px !important;
        padding: 0.7rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.25s !important;
    }}
    .stButton > button:hover {{
        background: {C_PRIMARY_MED} !important;
        border-color: {C_EMERALD} !important;
        box-shadow: 0 0 20px rgba(181,243,109,0.15) !important;
    }}
    .stButton > button[data-baseweb="base-button-primary"] {{
        background: linear-gradient(135deg, {C_EMERALD}, #A8E05A) !important;
        color: #031A17 !important;
        border: none !important;
        font-weight: 800 !important;
        box-shadow: 0 4px 20px rgba(181,243,109,0.25) !important;
    }}
    .stButton > button[data-baseweb="base-button-primary"]:hover {{
        box-shadow: 0 6px 30px rgba(181,243,109,0.35) !important;
        transform: translateY(-1px) !important;
    }}
    .stButton > button[data-baseweb="base-button-danger"] {{
        background: rgba(255,100,100,0.15) !important;
        color: #FF6B6B !important;
        border: 1px solid rgba(255,100,100,0.3) !important;
    }}

    /* === 익스팬더 === */
    .stExpander {{
        border: 1px solid {C_BORDER} !important;
        border-radius: 12px !important;
        background: {C_CARD} !important;
        color: {C_TEXT} !important;
    }}
    .stExpander > summary {{
        color: {C_EMERALD} !important;
        font-weight: 600 !important;
        padding: 1rem !important;
    }}
    .stExpander > div {{
        background: {C_CARD} !important;
        border-top: 1px solid {C_BORDER} !important;
        color: {C_TEXT} !important;
    }}

    /* === 토글 === */
    .stToggle > label {{
        color: {C_TEXT} !important;
    }}
    .stToggle > div > div {{
        background: {C_PRIMARY} !important;
    }}

    /* === info/warning/success 박스 === */
    .stAlert {{
        background: {C_CARD} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 12px !important;
        color: {C_TEXT} !important;
        padding: 1rem 1.25rem !important;
    }}
    .stAlert > div > div {{
        color: {C_TEXT_SEC} !important;
    }}
    .stAlert[data-testid="stAlert"] > div > div > svg {{
        color: {C_EMERALD} !important;
    }}
    div[data-testid="stAlert"] > div > div > div {{
        color: {C_TEXT_SEC} !important;
    }}

    /* === 폼 요소 === */
    input, select, textarea {{
        background: {C_PRIMARY} !important;
        color: {C_TEXT} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 8px !important;
        padding: 0.5rem 0.75rem !important;
    }}
    input:focus, select:focus, textarea:focus {{
        border-color: {C_EMERALD} !important;
        box-shadow: 0 0 0 2px rgba(181,243,109,0.15) !important;
    }}

    /* === 선택박스 === */
    .stSelectbox > div > div > div > div {{
        background: {C_PRIMARY} !important;
        color: {C_TEXT} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 8px !important;
    }}
    .stSelectbox > div > div > div > div:hover {{
        border-color: {C_EMERALD} !important;
    }}

    /* === Plotly 차트 컨테이너 === */
    .plotly-graph-div {{
        background: {C_CARD} !important;
        border: 1px solid {C_BORDER} !important;
        border-radius: 12px !important;
        padding: 1rem !important;
    }}

    /* === 컬럼 간격 === */
    .st-emotion-cache-qt983w {{
        gap: 1.5rem !important;
    }}
    /* === 바탕색에 따른 글자색 자동 조절 === */
    .stApp, .main, .appview-container, body, #root {{
        color: {C_TEXT} !important;
    }}
    /* 밝은 배경(카드 등)에는 어두운 글자 */
    .stCard, .stDataFrame, .stTable, .stMetric, .stAlert,
    div[style*="background:{C_CARD}"], div[style*="background:#0D2924"],
    div[style*="background:rgba(13,41,36"], div[style*="background-color:{C_CARD}"],

    /* 일반 패널/카드류 - 상속된 배경 따라 자동 조절 */
    .element-container, .stMarkdown, p, div, span, li, td, th,
    h1, h2, h3, h4, h5, h6 {{
        color: inherit !important;
    }}

    .stSidebar {{
        background: {C_BG_SECTION} !important;
    }}
    [data-testid="stSidebar"] {{
        background: {C_BG_SECTION} !important;
    }}
    </style>
    """, unsafe_allow_html=True)


inject_dashboard_css()
# 사이드바 텍스트 검정색 (data-testid 기반)
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] label div,
    [data-testid="stRadio"] label p,
    [data-testid="stRadio"] label span {{
        color: #111111 !important;
        opacity: 1 !important;
    }}
    .stSidebar {{
        background: {C_BG_SECTION} !important;
    }}
    [data-testid="stSidebar"] {{
        background: {C_BG_SECTION} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 캐시 & 초기 데이터
# ============================================================

@st.cache_resource
def get_gpr_manager():
    mgr = model.GPRManager()
    mgr.load_all()
    mgr.train_all()  # 앱 시작 시 기체별 모델 자동 학습
    return mgr

model.initialize_data_files()
gpr = get_gpr_manager()

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = []
if "data_dirty" not in st.session_state:
    st.session_state.data_dirty = False


# ============================================================
# 헬퍼 함수
# ============================================================

def reset_gpr_cache():
    get_gpr_manager.clear()
    global gpr
    gpr = get_gpr_manager()

def get_composition_options():
    return [(c["id"], c["name"]) for c in gpr.compositions]

def get_gases():
    return model.VALID_GASES

def fmt_energy(val):
    if val is None:
        return "—"
    return f"{val:.4f} eV"

def fmt_std(val):
    if val is None:
        return "—"
    return f"{val:.4f} eV"

def add_to_session_history(title, result_type, data):
    st.session_state.analysis_results.append({
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": title,
        "type": result_type,
        "data": data,
    })


def section_label(text):
    """섹션 라벨 (랜딩페이지 스타일)"""
    return f"""
    <div style="display:inline-flex;align-items:center;gap:0.4rem;
        font-size:0.75rem;font-weight:600;color:{C_EMERALD};
        text-transform:uppercase;letter-spacing:0.1em;margin-bottom:1rem">
        {text}
        <span style="width:20px;height:2px;background:{C_EMERALD};display:inline-block"></span>
    </div>
    """

def card(title, body, accent="emerald"):
    """카드 컴포넌트"""
    border_color = "rgba(255,100,100,0.3)" if accent == "red" else C_BORDER
    top_color = "#FF6B6B" if accent == "red" else C_EMERALD
    return f"""
    <div style="background:{C_CARD};border:1px solid {border_color};
        border-radius:14px;padding:1.5rem;position:relative;overflow:hidden;margin-bottom:1.5rem">
        <div style="position:absolute;top:0;left:0;right:0;height:2px;
            background:linear-gradient(90deg,transparent,{top_color},transparent);
            opacity:0;transition:opacity 0.3s"></div>
        <h3 style="font-size:1.1rem;font-weight:700;color:{C_TEXT};margin-bottom:0.75rem">{title}</h3>
        {body}
    </div>
    """


# ============================================================
# 사이드바
# ============================================================

# ============================================================
# 랜딩페이지 → 본 서비스 전환 로직
# ============================================================
if "show_dashboard" not in st.session_state:
    st.session_state.show_dashboard = False
    # 쿼리 파라미터로 대시보드 시작 요청 확인
    if "start_dashboard" in st.query_params and st.query_params.get("start_dashboard") == "1":
        st.session_state.show_dashboard = True
        # 파라미터 제거
        params = dict(st.query_params)
        if "start_dashboard" in params:
            del params["start_dashboard"]
            st.query_params.clear()
            for k, v in params.items():
                st.query_params[k] = v

if not st.session_state.show_dashboard:
    # 랜딩페이지 렌더링
    landing_inject_css()
    landing_render_header()
    landing_render_hero()
    landing_render_problem_solution()
    landing_render_features()
    landing_render_how_it_works()
    landing_render_expected_value()
    landing_render_final_cta()
    landing_render_footer()

    st.stop()

# ============================================================
# 사이드바
# ============================================================
with st.sidebar:
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:1.5rem;padding-bottom:1rem;
        border-bottom:1px solid {C_BORDER}">
        <svg width="32" height="32" viewBox="0 0 40 40" fill="none" style="flex-shrink:0">
            <path d="M20 4L36 12V28L20 36L4 28V12L20 4Z" stroke="{C_EMERALD}" stroke-width="1.5" fill="rgba(181,243,109,0.1)"/>
            <circle cx="20" cy="20" r="4" fill="{C_EMERALD}"/>
            <circle cx="14" cy="12" r="2.5" fill="rgba(120,210,160,0.6)"/>
            <circle cx="26" cy="12" r="2.5" fill="rgba(120,210,160,0.6)"/>
            <circle cx="14" cy="28" r="2.5" fill="rgba(120,210,160,0.6)"/>
            <circle cx="26" cy="28" r="2.5" fill="rgba(120,210,160,0.6)"/>
            <line x1="14" y1="12" x2="20" y2="20" stroke="rgba(120,210,160,0.4)" stroke-width="1"/>
            <line x1="26" y1="12" x2="20" y2="20" stroke="rgba(120,210,160,0.4)" stroke-width="1"/>
            <line x1="14" y1="28" x2="20" y2="20" stroke="rgba(120,210,160,0.4)" stroke-width="1"/>
            <line x1="26" y1="28" x2="20" y2="20" stroke="rgba(120,210,160,0.4)" stroke-width="1"/>
        </svg>
        <div>
            <div style="font-size:1.2rem;font-weight:800;letter-spacing:-0.03em;color:{C_TEXT}">{BRAND}</div>
            <div style="font-size:0.65rem;font-weight:600;color:{C_EMERALD};background:{C_EMERALD_SOFT};
                border:1px solid rgba(181,243,109,0.3);padding:0.15rem 0.5rem;border-radius:999px;
                letter-spacing:0.1em;text-transform:uppercase">AI × DFT</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="font-size:0.9rem;line-height:1.6;color:{C_TEXT_SEC}">
        <strong style="color:{C_TEXT}">DFT 계산 결과 기반 AI(GPR) 소재 탐색 웹 서비스</strong><br><br>
        MXene 표면의 O·F·OH 조성비에 따른 CO₂, H₂O, SO₂ 흡착에너지를<br>
        Gaussian Process Regression으로 예측하고,<br>
        유망 조성과 추가 계산 후보를 추천합니다.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    menu_options = {
        "🏠 개요": "home",
        "📊 데이터 관리": "data",
        "🧠 모델 상태": "model_status",
        "🔮 흡착에너지 예측": "predict",
        "⚖️ 3기체 비교": "compare",
        "⭐ 유망 조성 추천": "recommend_promise",
        "🔬 DFT 계산 후보 추천": "recommend_dft",
        "📥 다운로드": "download",
    }

    choice = st.radio("원하는 기능을 선택하세요", list(menu_options.keys()))
    menu_key = menu_options[choice]

    st.markdown("---")

    # === 설정 섹션 (각 파라미터 의미 설명 포함) ===
    st.markdown(section_label("설정 — 추천 기준 조절"), unsafe_allow_html=True)

    st.markdown(f"""
    <div style="font-size:0.75rem;color:{C_TEXT_SEC};line-height:1.5;margin-bottom:0.75rem">
        아래 4개 수치는 <strong style="color:{C_EMERALD}">추천 계산식</strong>에 들어가는 가중치입니다.
        조절하면 추천 결과가 실시간 바뀝니다.
    </div>
    """, unsafe_allow_html=True)

    # w_sel 카드
    st.markdown(f"""
    <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
        padding:0.75rem 1rem;margin-bottom:0.75rem">
        <div style="font-size:0.8rem;font-weight:700;color:{C_TEXT};margin-bottom:0.2rem">① w_sel — 선택성 가중치</div>
        <div style="font-size:0.75rem;color:{C_TEXT_SEC};line-height:1.4;margin-bottom:0.2rem">
            CO₂가 H₂O·SO₂보다 <strong style="color:{C_EMERALD}">상대적으로 더 강한</strong> 조성을 우대하는 정도
        </div>
        <div style="font-size:0.7rem;color:{C_TEXT_SEC};line-height:1.3">
            <strong style="color:{C_TEXT}">0:</strong> 선택성 무시 (CO₂ 강도만) &nbsp;|&nbsp; 
            <strong style="color:{C_TEXT}">↑:</strong> CO₂ 우위 조성 높게 평가
        </div>
        {st.slider("w_sel", min_value=0.0, max_value=5.0, value=model.DEFAULT_W_SEL, step=0.1, key="w_sel")}
    </div>
    """, unsafe_allow_html=True)

    # w_unc 카드
    st.markdown(f"""
    <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
        padding:0.75rem 1rem;margin-bottom:0.75rem">
        <div style="font-size:0.8rem;font-weight:700;color:{C_TEXT};margin-bottom:0.2rem">② w_unc — 불확실성 페널티</div>
        <div style="font-size:0.75rem;color:{C_TEXT_SEC};line-height:1.4;margin-bottom:0.2rem">
            예측 <strong style="color:{C_ACCENT}">Uncertainty(표준편차)</strong>가 큰 조성을 얼마나 낮게 평가할지
        </div>
        <div style="font-size:0.7rem;color:{C_TEXT_SEC};line-height:1.3">
            <strong style="color:{C_TEXT}">0:</strong> Uncertainty 무시 &nbsp;|&nbsp; 
            <strong style="color:{C_TEXT}">↑:</strong> 불확실 큰 조성 → 점수 하락 → 추천 배제
        </div>
        {st.slider("w_unc", min_value=0.0, max_value=5.0, value=model.DEFAULT_W_UNC, step=0.1, key="w_unc")}
    </div>
    """, unsafe_allow_html=True)

    # k_ucb 카드
    st.markdown(f"""
    <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
        padding:0.75rem 1rem;margin-bottom:0.75rem">
        <div style="font-size:0.8rem;font-weight:700;color:{C_TEXT};margin-bottom:0.2rem">③ k — UCB 계수 <span style="font-size:0.7rem;color:{C_TEXT_SEC}">(DFT 후보 추천용)</span></div>
        <div style="font-size:0.75rem;color:{C_TEXT_SEC};line-height:1.4;margin-bottom:0.2rem">
            "모델이 잘 모르는 지점"을 <strong style="color:#FF6B6B">얼마나 적극적으로 탐색</strong>할지
        </div>
        <div style="font-size:0.7rem;color:{C_TEXT_SEC};line-height:1.3">
            <strong style="color:{C_TEXT}">0:</strong> Uncertainty 무시 (확실한 조성만) &nbsp;|&nbsp; 
            <strong style="color:{C_TEXT}">↑:</strong> 불확실 큰 조성도 탐색
        </div>
        {st.slider("k_ucb", min_value=0.0, max_value=5.0, value=model.DEFAULT_K_UCB, step=0.1, key="k_ucb")}
    </div>
    """, unsafe_allow_html=True)

    # threshold_std 설명 카드
    st.markdown(f"""
    <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
        padding:0.75rem 1rem;margin-bottom:0.75rem">
        <div style="font-size:0.85rem;font-weight:700;color:{C_TEXT};margin-bottom:0.25rem">
            ④ Uncertainty 임계값 — DFT 후보 추천용
        </div>
        <div style="font-size:0.75rem;color:{C_TEXT_SEC};line-height:1.5;margin-bottom:0.5rem">
            "불확실성이 높다"고 판단할 <strong style="color:{C_ACCENT}">기준선</strong>입니다.
            이 값보다 std가 큰 조성만 DFT 계산 후보로 추천됩니다.
            <strong style="color:#FF6B6B">DFT 계산 후보 추천</strong>에서만 사용됩니다.
        </div>
        <div style="font-size:0.7rem;color:{C_TEXT_SEC};line-height:1.4;margin-bottom:0.5rem;
            background:rgba(123,198,160,0.1);border-left:2px solid {C_ACCENT};padding:0.4rem 0.6rem">
            <strong style="color:{C_TEXT}">역할:</strong><br>
            std_CO₂ ≥ <strong style="color:{C_ACCENT}">threshold_std</strong> → "불확실성 높음" 판정 → 추천 리스트에 포함<br>
            std_CO₂ < <strong style="color:{C_ACCENT}">threshold_std</strong> → 제외<br>
            <span style="font-size:0.7rem;color:{C_TEXT_SEC}">
            • 값이 작을수록: 더 많은 조성이 "불확실"로 분류 → 더 많은 후보 추천<br>
            • 값이 클수록: 정말 불확실한 조성만 걸러짐 → 후보 적지만 확실함
            </span>
        </div>
        {st.number_input(
            "임계값 (eV)",
            min_value=0.0, max_value=1.0, value=model.UNCERTAINTY_LOW_MAX, step=0.01,
            key="threshold_std",
        )}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # === 데이터 현황 (더 명확한 설명과 함께) ===
    st.markdown(section_label("데이터 현황"), unsafe_allow_html=True)

    summary = model.get_data_summary(gpr)

    # 3개 메트릭 카드 가로 배치
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
            padding:0.75rem;text-align:center">
            <div style="font-size:1.8rem;font-weight:800;color:{C_EMERALD};line-height:1">
                {summary["compositions_count"]}
            </div>
            <div style="font-size:0.7rem;color:{C_TEXT_SEC};margin-top:0.25rem">
                정의된 조성 수<br>
                <span style="font-size:0.65rem">(O·F·OH 비율 정의된 조성)</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
            padding:0.75rem;text-align:center">
            <div style="font-size:1.8rem;font-weight:800;color:{C_EMERALD};line-height:1">
                {summary["total_rows"]}
            </div>
            <div style="font-size:0.7rem;color:{C_TEXT_SEC};margin-top:0.25rem">
                총 데이터 행<br>
                <span style="font-size:0.65rem">(조성 × 기체 조합 수)</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
            padding:0.75rem;text-align:center">
            <div style="font-size:1.8rem;font-weight:800;color:{'#B5F36D' if summary['filled_rows'] > 0 else '#FF6B6B'};line-height:1">
                {summary["filled_rows"]}
            </div>
            <div style="font-size:0.7rem;color:{C_TEXT_SEC};margin-top:0.25rem">
                수치 입력 행<br>
                <span style="font-size:0.65rem">(DFT 값 채워진 행)</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="font-size:0.75rem;color:{C_TEXT_SEC};line-height:1.5;margin-top:0.75rem;
        background:{C_CARD};border:1px solid {C_BORDER};border-radius:8px;padding:0.6rem 0.8rem">
        <strong style="color:{C_TEXT}">기체별 학습 데이터:</strong>
    </div>
    """, unsafe_allow_html=True)

    for gas in model.VALID_GASES:
        info = summary["per_gas"][gas]
        has_model = "✅ 학습됨" if info["model_exists"] else "❌ 모델 없음"
        color = C_EMERALD if info["model_exists"] else "#FF6B6B"
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.3rem">
            <span style="font-size:0.8rem;font-weight:600;color:{color}">{gas}</span>
            <span style="font-size:0.75rem;color:{C_TEXT_SEC}">: {info['count']}개 데이터</span>
            <span style="margin-left:auto;font-size:0.7rem;font-weight:600;color:{color}">{has_model}</span>
        </div>
        """, unsafe_allow_html=True)

    # LOO-CV 섹션 제거 (간결하게 유지)


# ============================================================
# 화면 렌더링 함수
# ============================================================

def render_home():
    st.markdown(section_label("개요"), unsafe_allow_html=True)

    st.markdown(f"""
    <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:14px;
        padding:2rem;position:relative;overflow:hidden;margin-bottom:2rem">
        <div style="position:absolute;top:0;left:0;right:0;height:2px;
            background:linear-gradient(90deg,transparent,{C_EMERALD},transparent)"></div>
        <h1 style="font-size:2rem;font-weight:800;letter-spacing:-0.02em;color:{C_TEXT};
            margin-bottom:0.75rem">🌍 CO₂ MXene 탐색기</h1>
        <p style="font-size:1rem;line-height:1.7;color:{C_TEXT_SEC};max-width:700px">
            MXene 표면 조성(O·F·OH)에 따른 CO₂ 포집 흡착 특성을 탐색하는 웹 서비스입니다.<br><br>
            DFT 계산 결과를 <strong style="color:{C_EMERALD}">Gaussian Process Regression(GPR)</strong>으로 학습하여,
            아직 계산되지 않은 조성의 흡착에너지를 예측하고 유망 후보를 추천합니다.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 주요 기능", unsafe_allow_html=True)

    features = [
        ("📊 데이터 관리", "DFT 흡착에너지 데이터 조회 및 편집"),
        ("🔮 흡착에너지 예측", "특정 조성·기체의 흡착에너지와 Uncertainty 예측"),
        ("⚖️ 3기체 비교", "한 조성에서 CO₂·H₂O·SO₂ 흡착 특성 비교"),
        ("⭐ 유망 조성 추천", "CO₂ 흡착 강도 + 경쟁 기체 대비 상대 지표로 유망 조성 추천"),
        ("🔬 DFT 후보 추천", "예측 Uncertainty가 큰 조성을 탐색 중심으로 추천"),
        ("📥 다운로드", "분석 결과를 CSV 및 종합 보고서로 다운로드"),
    ]

    cols = st.columns(3)
    for i, (title, desc) in enumerate(features):
        col = cols[i % 3]
        with col:
            st.markdown(card(title, f"<p style='font-size:0.85rem;color:{C_TEXT_SEC};line-height:1.5'>{desc}</p>"), unsafe_allow_html=True)

    st.markdown("### 사용 방법", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:12px;
        padding:1.25rem;font-size:0.95rem;line-height:1.8;color:{C_TEXT_SEC}">
        1. 좌측 사이드바에서 원하는 기능을 선택하세요.<br>
        2. 조성을 선택하거나 직접 입력하세요.<br>
        3. 실행 버튼을 눌러 결과를 확인하세요.<br>
        4. 결과를 CSV 또는 보고서로 다운로드할 수 있습니다.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 주의 사항", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:{C_EMERALD_SOFT};border:1px solid rgba(181,243,109,0.2);
        border-left:3px solid {C_EMERALD};border-radius:0 8px 8px 0;
        padding:1rem 1.25rem;font-size:0.9rem;line-height:1.7;color:{C_TEXT_SEC}">
        • 현재 모델은 <strong style="color:{C_TEXT}">7개 대표 조성</strong> 데이터로 학습됩니다 (기체별 7개).<br>
        • 학습 데이터와 조성 공간이 먼 지점일수록 예측 Uncertainty가 커집니다.<br>
        • 예측 결과는 <strong style="color:{C_EMERALD}">DFT 계산을 대체하지 않으며</strong>, 참고 자료로 활용해야 합니다.<br>
        • <strong style="color:#FF6B6B">C5(O:F=50:50)</strong>는 세 기체 흡착에너지가 모두 양수이며,
          CO₂가 H₂O·SO₂보다 상대적으로 유리한 유일한 학습 데이터입니다.
    </div>
    """, unsafe_allow_html=True)


def render_data_management():
    st.markdown(section_label("데이터 관리"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        DFT 계산으로 얻은 <strong style="color:{C_TEXT}">흡착에너지 데이터</strong>를 조회하고 편집할 수 있습니다.
    </p>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📋 조성 정의", "📈 흡착에너지 데이터", "✅ 데이터 검증"])

    with tab1:
        st.markdown("대표 표면 조성 정의 (7종)", unsafe_allow_html=True)
        comp_df = pd.DataFrame(gpr.compositions)
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
            padding:1rem;font-size:0.9rem;color:{C_TEXT_SEC};line-height:1.6;margin-top:1rem">
            <strong style="color:{C_TEXT}">조성 표현:</strong><br>
            O, F, OH의 표면 분율 (합 = 1). 이 분율들이 GPR 모델의 입력 피처(X)로 사용됩니다.
        </div>
        """, unsafe_allow_html=True)

        # === 기존 조성 삭제 ===
        st.markdown("🗑️ 기존 조성 삭제", unsafe_allow_html=True)
        del_cid = st.selectbox("삭제할 조성 ID 선택", options=[c["id"] for c in gpr.compositions], key="del_cid")
        if st.button("🗑️ 조성 삭제", type="primary"):
            existing_comp = gpr.get_composition_by_id(del_cid)
            if existing_comp:
                gpr.compositions = [c for c in gpr.compositions if c["id"] != del_cid]
                with open(model.COMPOSITIONS_FILE, "w", encoding="utf-8") as f:
                    json.dump({"compositions": gpr.compositions}, f, indent=2, ensure_ascii=False)
                st.success(f"조성 '{del_cid}' 삭제 완료!")
                st.rerun()
            else:
                st.error(f"조성을 찾을 수 없습니다: {del_cid}")

        st.markdown("---", unsafe_allow_html=True)

        # === 새 조성 추가 (숫자 직접 입력) ===
        st.markdown("➕ 새로운 조성 추가", unsafe_allow_html=True)
        with st.expander("새 조성 정의하기"):
            st.markdown(f"""
            <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:8px;
                padding:0.75rem 1rem;margin-bottom:0.75rem;font-size:0.8rem;color:{C_TEXT_SEC};line-height:1.5">
                조성 분율의 합은 <strong style="color:{C_EMERALD}">1</strong>이 되어야 합니다.
                아래 입력칸에 값을 넣으면 실시간 합이 표시됩니다.
            </div>
            """, unsafe_allow_html=True)

            new_id = st.text_input("조성 ID (예: C8)", value="C8")
            new_name = st.text_input("조성 이름 (선택 가능)", value="")

            col_o, col_f, col_oh, col_sum = st.columns([1, 1, 1, 0.5])
            with col_o:
                new_o = st.number_input("O 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
            with col_f:
                new_f = st.number_input("F 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
            with col_oh:
                new_oh = st.number_input("OH 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
            total_frac = new_o + new_f + new_oh
            with col_sum:
                st.markdown(f"""
                <div style="text-align:center;padding:0.5rem;
                    background:{C_EMERALD_SOFT if abs(total_frac-1.0)<0.01 else 'rgba(255,100,100,0.1)'};
                    border-radius:6px;margin:0 auto">
                    <div style="font-size:0.65rem;color:{C_TEXT_SEC}">분율 합</div>
                    <div style="font-size:1.1rem;font-weight:700;
                        color:{'#B5F36D' if abs(total_frac-1.0)<0.01 else '#FF6B6B'}">
                        {total_frac:.2f}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # 조성 시각화 (수평 막대)
            if total_frac > 0:
                st.markdown(f"""
                <div style="margin-top:0.5rem">
                    <div style="display:flex;height:10px;border-radius:5px;overflow:hidden;
                        background:{C_PRIMARY};margin-bottom:0.25rem">
                        <div style="width:{new_o*100/total_frac if total_frac>0 else 0}%;background:#B5F36D"></div>
                        <div style="width:{new_f*100/total_frac if total_frac>0 else 0}%;background:#7BC6A0"></div>
                        <div style="width:{new_oh*100/total_frac if total_frac>0 else 0}%;background:#FFA500"></div>
                    </div>
                    <div style="display:flex;font-size:0.7rem;color:{C_TEXT_SEC};justify-content:space-between">
                        <span>O: {new_o:.2f}</span>
                        <span>F: {new_f:.2f}</span>
                        <span>OH: {new_oh:.2f}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="font-size:0.75rem;color:{C_TEXT_SEC};margin-top:0.25rem;
                    font-style:italic">분율을 입력하면 조성 비율이 표시됩니다.</div>
                """, unsafe_allow_html=True)

            new_desc = st.text_input("설명 (선택)", value="")

            if st.button("조성 추가", type="primary"):
                new_comp = {
                    "id": new_id.strip(),
                    "name": new_name.strip() if new_name.strip() else f"{new_id} 조성",
                    "O": new_o,
                    "F": new_f,
                    "OH": new_oh,
                    "description": new_desc.strip(),
                }
                ok, msg = model.validate_composition(new_comp)
                if not ok:
                    st.error(f"조성 검증 실패: {msg}")
                else:
                    existing_ids = [c["id"] for c in gpr.compositions]
                    if new_comp["id"] in existing_ids:
                        st.error(f"이미 존재하는 조성 ID입니다: {new_comp['id']}")
                    else:
                        gpr.compositions.append(new_comp)
                        with open(model.COMPOSITIONS_FILE, "w", encoding="utf-8") as f:
                            json.dump({"compositions": gpr.compositions}, f, indent=2, ensure_ascii=False)
                        st.success(f"조성 '{new_comp['id']}' ({new_comp['name']}) 추가 완료!")
                        st.rerun()

    with tab2:
        st.markdown("흡착에너지 데이터 (DFT 계산값)", unsafe_allow_html=True)

        if len(gpr.df) == 0:
            st.warning("아직 데이터가 없습니다. 템플릿을 확인하거나 데이터를 입력해주세요.")
        else:
            df_display = gpr.df.copy()
            df_display["adsorption_energy_eV"] = df_display["adsorption_energy_eV"].fillna("")

            st.dataframe(df_display, use_container_width=True, hide_index=True)

            st.markdown(f"""
            <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
                padding:1rem;font-size:0.9rem;color:{C_TEXT_SEC};line-height:1.6;margin-top:1rem">
                <strong style="color:{C_TEXT}">데이터 형식:</strong><br>
                • <code>composition_id</code>: 조성 ID (C1~C7 등)<br>
                • <code>gas</code>: 기체 종류 (CO2, H2O, SO2)<br>
                • <code>adsorption_energy_eV</code>: 흡착에너지 (eV, 음수 = 강한 흡착)<br>
                • <code>notes</code>: 메모/출처 (선택)
            </div>
            """, unsafe_allow_html=True)

        st.markdown("➕ 데이터 행 추가", unsafe_allow_html=True)
        with st.expander("새 데이터 행 추가하기"):
            add_col1, add_col2, add_col3, add_col4 = st.columns(4)
            with add_col1:
                add_cid = st.selectbox("조성 ID", options=[c["id"] for c in gpr.compositions], key="add_cid")
            with add_col2:
                add_gas = st.selectbox("기체", options=model.VALID_GASES, key="add_gas")
            with add_col3:
                add_energy = st.text_input("흡착에너지 (eV)", value="", key="add_energy", help="숫자로 입력. 예: -0.85")
            with add_col4:
                add_notes = st.text_input("notes (선택)", value="", key="add_notes")

            if st.button("데이터 행 추가", type="primary"):
                comp = gpr.get_composition_by_id(add_cid)
                if comp is None:
                    st.error(f"존재하지 않는 조성 ID: {add_cid}")
                else:
                    try:
                        energy_val = float(add_energy) if add_energy.strip() else ""
                    except ValueError:
                        st.error("흡착에너지가 올바른 숫자가 아닙니다.")
                        st.stop()

                    new_row = {
                        "composition_id": add_cid,
                        "gas": add_gas,
                        "adsorption_energy_eV": energy_val,
                        "notes": add_notes.strip(),
                    }

                    ok, msg = model.add_data_and_retrain(gpr, new_row)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(f"추가 실패: {msg}")

        st.markdown("✏️ 데이터 값 수정", unsafe_allow_html=True)
        with st.expander("특정 행의 흡착에너지 수정"):
            edit_cid = st.selectbox("조성 ID", options=[c["id"] for c in gpr.compositions], key="edit_cid")
            edit_gas = st.selectbox("기체", options=model.VALID_GASES, key="edit_gas")

            mask = (gpr.df["composition_id"] == edit_cid) & (gpr.df["gas"] == edit_gas)
            existing_row = gpr.df[mask]
            if len(existing_row) == 0:
                st.warning("해당 조합의 데이터가 없습니다. 먼저 추가하세요.")
                current_energy = ""
            else:
                current_energy = existing_row.iloc[0]["adsorption_energy_eV"]
                if current_energy == "" or (isinstance(current_energy, float) and np.isnan(current_energy)):
                    current_energy = ""
                else:
                    current_energy = str(current_energy)

            edit_energy = st.text_input("새로운 흡착에너지 (eV)", value=current_energy, key="edit_energy")
            if st.button("수정", type="primary"):
                if edit_energy.strip() == "":
                    new_val = ""
                else:
                    try:
                        new_val = float(edit_energy)
                    except ValueError:
                        st.error("올바른 숫자를 입력해주세요.")
                        st.stop()

                idx = gpr.df.index[mask]
                if len(idx) > 0:
                    gpr.df.loc[idx[0], "adsorption_energy_eV"] = new_val
                    st.success(f"{edit_cid} + {edit_gas} 데이터 수정 완료.")
                    st.rerun()

        st.markdown("⚠️ 데이터 초기화", unsafe_allow_html=True)
        st.warning("이 버튼을 누르면 adsorption.csv가 템플릿(빈 흡착에너지)으로 초기화됩니다.")
        if st.button("데이터 초기화 (주의!)", type="primary"):
            model.initialize_data_files()
            gpr.df = model.load_adsorption_data()
            st.success("데이터가 템플릿으로 초기화되었습니다.")
            st.rerun()

    with tab3:
        st.markdown("데이터 검증 결과", unsafe_allow_html=True)

        issues = []

        st.markdown("**조성 검증**", unsafe_allow_html=True)
        comp_issues = []
        for c in gpr.compositions:
            ok, msg = model.validate_composition(c)
            if not ok:
                comp_issues.append(f"{c['id']}: {msg}")
        if comp_issues:
            for issue in comp_issues:
                st.error(f"⚠️ {issue}")
                issues.append(issue)
        else:
            st.success(f"✅ 모든 조성({len(gpr.compositions)}개)의 분율 합이 1이고, 각 분율이 0~1 범위입니다.")

        st.markdown("**흡착 데이터 검증**", unsafe_allow_html=True)
        if len(gpr.df) > 0:
            for idx, row in gpr.df.iterrows():
                ok, msg = model.validate_adsorption_row(row, gpr.compositions)
                if not ok:
                    st.error(f"⚠️ 행 {idx}: {msg}")
                    issues.append(msg)
            st.success(f"✅ {len(gpr.df)}행 중 검증 통과.")
        else:
            st.info("검증할 데이터가 없습니다.")

        st.markdown("**중복 확인**", unsafe_allow_html=True)
        dup_count = 0
        for gas in model.VALID_GASES:
            gas_df = gpr.df[gpr.df["gas"] == gas]
            dup_mask = gas_df.duplicated(subset=["composition_id"], keep=False)
            dup_count += dup_mask.sum()
        if dup_count > 0:
            st.error(f"⚠️ 중복 행이 {dup_count}개 있습니다.")
            issues.append(f"중복 행 {dup_count}개")
        else:
            st.success("✅ 중복 행 없음.")

        if not issues:
            st.success("🎉 모든 데이터 검증이 통과되었습니다.")


def render_model_status():
    st.markdown(section_label("모델 상태"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        <strong style="color:{C_TEXT}">Gaussian Process Regression(GPR)</strong> 모델 현황입니다.<br>
        기체별로 흡착에너지 데이터를 학습하여, 새로운 조성의 흡착에너지를 예측할 수 있게 합니다.
    </p>
    """, unsafe_allow_html=True)

    summary = model.get_data_summary(gpr)

    st.markdown("기체별 학습 상태", unsafe_allow_html=True)

    for gas in model.VALID_GASES:
        info = summary["per_gas"][gas]
        col1, col2, col3 = st.columns([1, 2, 3])
        with col1:
            status_icon = "✅ 학습됨" if info["model_exists"] else "❌ 학습 안 됨"
            st.markdown(f"### {gas}")
            st.text(status_icon)
        with col2:
            st.metric("학습 데이터 개수", info["count"])
        with col3:
            if info["model_exists"]:
                st.success("예측 가능")
            else:
                st.warning("데이터 부족 (최소 2개 필요)")

        if info["count"] > 0:
            st.markdown("**학습에 사용된 조성:**", unsafe_allow_html=True)

            X, y = gpr.get_Xy_for_gas(gas)
            comp_map = {c["id"]: c for c in gpr.compositions}

            # 데이터 테이블로 표시 (밝은 텍스트)
            data_rows = []
            for i in range(len(X)):
                found_id = None
                for cid, c in comp_map.items():
                    if abs(c["O"] - X[i][0]) < 0.001 and abs(c["F"] - X[i][1]) < 0.001 and abs(c["OH"] - X[i][2]) < 0.001:
                        found_id = cid
                        break
                if found_id:
                    data_rows.append({
                        "조성 ID": found_id,
                        "조성명": comp_map[cid]["name"],
                        "O": f"{X[i][0]:.3f}",
                        "F": f"{X[i][1]:.3f}",
                        "OH": f"{X[i][2]:.3f}",
                        "흡착에너지 (eV)": f"{y[i]:.4f}",
                    })
                else:
                    data_rows.append({
                        "조성 ID": "-",
                        "조성명": f"O={X[i][0]:.3f},F={X[i][1]:.3f},OH={X[i][2]:.3f}",
                        "O": f"{X[i][0]:.3f}",
                        "F": f"{X[i][1]:.3f}",
                        "OH": f"{X[i][2]:.3f}",
                        "흡착에너지 (eV)": f"{y[i]:.4f}",
                    })

            if data_rows:
                df_data = pd.DataFrame(data_rows)
                st.dataframe(df_data, use_container_width=True, hide_index=True)

            # 막대 그래프: 조성별 흡착에너지
            gas_name_kr = {"CO2": "이산화탄소(CO₂)", "H2O": "물(H₂O)", "SO2": "이산화황(SO₂)"}[gas]
            st.markdown(
                f'<p style="color:#FFFFFF;font-size:0.9rem;margin-bottom:0.5rem">'
                f'<b>{gas_name_kr} 흡착에너지</b> — DFT로 계산한 {len(y)}개 학습 조성의 '
                f'흡착에너지(eV) 분포. 음수(녹색)는 유리한 흡착, 양수(적색)는 불리한 흡착.</p>',
                unsafe_allow_html=True,
            )
            fig = go.Figure()
            labels = [f"#{i+1}" for i in range(len(y))]
            colors = [C_EMERALD if val < 0 else "#FF6B6B" for val in y]
            fig.add_trace(go.Bar(
                x=labels,
                y=y,
                marker_color=colors,
                error_y=dict(type="data", array=[0.05]*len(y), visible=False),
            ))
            fig.update_layout(
                title=f"{gas} 학습 데이터 — 흡착에너지",
                xaxis_title="학습 포인트",
                yaxis_title="흡착에너지 (eV)",
                height=250,
                showlegend=False,
                plot_bgcolor=C_CARD,
                paper_bgcolor=C_CARD,
                font=dict(color="#FFFFFF", size=11),
                yaxis=dict(gridcolor=C_BORDER, zeroline=True, zerolinecolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
                xaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
            )
            # 0선 강조
            fig.add_shape(
                type="line",
                x0=-0.5, y0=0, x1=len(y)-0.5, y1=0,
                line=dict(color=C_TEXT_SEC, width=1, dash="dash"),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---", unsafe_allow_html=True)

    # C5 특별 주의사항
    st.markdown(section_label("C5 특별 주의사항"), unsafe_allow_html=True)
    st.info(
        "C5(O:F=50:50)는 학습 데이터 중 **유일하게 세 기체 흡착에너지가 모두 양수**인 조성입니다.\n\n"
        "  - CO₂: +0.2328 eV (다른 6개 조성: 모두 음수)\n"
        "  - H₂O: +0.3147 eV (다른 6개 조성: 모두 음수)\n"
        "  - SO₂: +0.4842 eV (다른 6개 조성: 모두 음수)\n\n"
        "이로 인해 Leave-One-Out 교차검증에서 C5가 모든 기체에서 **최대 예측 오차**를 기록했습니다.\n"
        "  - CO₂ LOO 오차: 최대 0.40 eV (실제=+0.2328, 예측=-0.1658)\n"
        "  - H₂O LOO 오차: 최대 0.72 eV\n"
        "  - SO₂ LOO 오차: 최대 1.07 eV\n\n"
        "C5는 **절대 흡착은 약하지만(모두 양수), 유일하게 CO₂가 H₂O·SO₂보다 상대적으로 유리한(덜 양수)** 조성입니다.\n"
        "이 특이한 데이터 포인트가 모델의 F-rich 영역 예측에 큰 영향을 주므로,\n"
        "C5 인근 조성(O:F 비율이 높은 영역)의 예측은 특히 주의가 필요합니다."
    )

    st.markdown("---", unsafe_allow_html=True)

    # 재학습
    st.markdown(section_label("재학습"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:0.95rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1rem">
        데이터를 추가/수정한 후 모델 예측을 갱신하려면 재학습을 실행하세요.
    </p>
    """, unsafe_allow_html=True)

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        if st.button("🔄 전체 기체 재학습", type="primary"):
            results = gpr.train_all()
            for gas, (ok, msg) in results.items():
                if ok:
                    st.success(f"{gas}: {msg}")
                else:
                    st.warning(f"{gas}: {msg}")
            st.rerun()
    with col_info:
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
            padding:1rem;font-size:0.9rem;color:{C_TEXT_SEC};line-height:1.6">
            <strong style="color:{C_TEXT}">재학습 후:</strong><br>
            • 변경된 데이터로 GPR 모델이 다시 학습됩니다.<br>
            • 이후 예측·추천 결과가 새 모델 기준으로 갱신됩니다.<br>
            • 앱 재시작 시 files에서 다시 로드되므로, 데이터 수정이 files에도 반영되었는지 확인하세요.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---", unsafe_allow_html=True)

    # 데이터 요약
    st.markdown(section_label("데이터 요약"), unsafe_allow_html=True)
    summary = model.get_data_summary(gpr)
    st.write(f"- **총 데이터 행:** {summary['total_rows']}")
    st.write(f"- **수치 입력 행:** {summary['filled_rows']}")
    st.write(f"- **정의된 조성 수:** {summary['compositions_count']}")
    st.write("- **기체 목록:** " + ", ".join(model.VALID_GASES))


def render_prediction():
    st.markdown(section_label("흡착에너지 예측"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        특정 표면 조성에서 특정 기체의 <strong style="color:{C_EMERALD}">흡착에너지</strong>와
        예측 <strong style="color:{C_ACCENT}">Uncertainty</strong>를 확인합니다.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("1. 표면 조성 선택", unsafe_allow_html=True)

    col_sel, col_direct = st.columns([1, 1])

    with col_sel:
        st.markdown("**기존 조성 선택**", unsafe_allow_html=True)
        comp_options = get_composition_options()
        selected_comp_id = st.selectbox(
            "조성 선택",
            options=[c[0] for c in comp_options],
            format_func=lambda x: f"{x} — {dict(comp_options)[x]}",
            key="pred_comp_sel",
        )
        selected_comp = gpr.get_composition_by_id(selected_comp_id)
        if selected_comp:
            st.text(f"선택 조성: {selected_comp['name']}")
            st.text(f"O={selected_comp['O']:.3f}, F={selected_comp['F']:.3f}, OH={selected_comp['OH']:.3f}")

    with col_direct:
        st.markdown("**직접 입력**", unsafe_allow_html=True)
        d_o = st.number_input("O 분율", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="pred_do")
        d_f = st.number_input("F 분율", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="pred_df")
        d_oh = st.number_input("OH 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01, key="pred_doh")

        direct_comp = {"O": d_o, "F": d_f, "OH": d_oh}
        ok, msg = model.validate_composition(direct_comp)
        if not ok:
            st.error(f"⚠️ 조성 검증 오류: {msg}")
        else:
            st.success("✅ 조성 분율 합 = 1 (검증 통과)")

    use_direct = st.toggle("직접 입력 값 사용", value=False, key="pred_use_direct")
    if use_direct:
        if not ok:
            st.error("직접 입력 조성이 검증되지 않았습니다. 값을 확인해주세요.")
            st.stop()
        comp_for_pred = direct_comp
        comp_label = f"직접 입력 (O={d_o:.3f}, F={d_f:.3f}, OH={d_oh:.3f})"
    else:
        if selected_comp is None:
            st.error("조성을 선택해주세요.")
            st.stop()
        comp_for_pred = {"O": selected_comp["O"], "F": selected_comp["F"], "OH": selected_comp["OH"]}
        comp_label = f"{selected_comp['name']} ({selected_comp['id']})"

    st.markdown("2. 기체 선택", unsafe_allow_html=True)
    gas = st.selectbox("예측할 기체", options=model.VALID_GASES, key="pred_gas")

    st.markdown("3. 예측 실행", unsafe_allow_html=True)
    if st.button("🔮 흡착에너지 예측", type="primary", key="pred_run"):
        per_gas = model.get_data_summary(gpr)["per_gas"]
        if not per_gas[gas]["model_exists"]:
            st.error(f"{gas} 모델이 없습니다. 흡착 데이터를 입력하고 재학습해주세요. (현재 {per_gas[gas]['count']}개)")
            st.stop()

        result = gpr.predict(gas, comp_for_pred)

        if not result["model_exists"]:
            st.error(result["message"])
            st.stop()

        result_record = {
            "composition": comp_for_pred,
            "composition_label": comp_label,
            "gas": gas,
            "mean": result["mean"],
            "std": result["std"],
            "uncertainty_level": model.classify_uncertainty_level(result["std"]),
            "caveat": model.make_prediction_caveat(result["std"], composition_id=None),
        }
        add_to_session_history(f"{comp_label} — {gas} 흡착에너지 예측", "prediction", result_record)

        # 결과
        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📊 예측 결과", unsafe_allow_html=True)

        uncertainty_level = model.classify_uncertainty_level(result["std"])
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:12px;
            padding:1.25rem;margin-bottom:1rem">
            <div style="font-size:1rem;font-weight:700;color:{C_TEXT};margin-bottom:0.75rem">📊 예측 결과</div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem">
                <div>
                    <div style="font-size:0.8rem;color:{C_TEXT_SEC};margin-bottom:0.2rem">예측 흡착에너지</div>
                    <div style="font-size:1.5rem;font-weight:800;color:{C_EMERALD}">{fmt_energy(result["mean"])}</div>
                </div>
                <div>
                    <div style="font-size:0.8rem;color:{C_TEXT_SEC};margin-bottom:0.2rem">예측 표준편차 (Uncertainty)</div>
                    <div style="font-size:1.5rem;font-weight:800;color:{C_ACCENT}">{fmt_std(result["std"])}</div>
                </div>
                <div>
                    <div style="font-size:0.8rem;color:{C_TEXT_SEC};margin-bottom:0.2rem">Uncertainty 수준</div>
                    <div style="font-size:1.5rem;font-weight:800;color:{'#FF6B6B' if uncertainty_level == '높음' else C_EMERALD}">{uncertainty_level}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=[gas],
            y=[result["mean"]],
            error_y=dict(type="data", array=[result["std"]], visible=True),
            marker_color=C_EMERALD,
            name="예측값",
        ))
        st.markdown(
            f'<p style="color:#FFFFFF;font-size:0.9rem;margin-bottom:0.5rem">'
            f'<b>{comp_label}</b> — 선택한 조성에서 {gas}의 흡착에너지 예측값. '
            f'막대는 GPR 예측 평균, 오차막대는 LOO 교차검증 표준편차.</p>',
            unsafe_allow_html=True,
        )
        fig.update_layout(
            title=f"{comp_label} — {gas} 흡착에너지 예측",
            yaxis_title="흡착에너지 (eV)",
            height=400,
            showlegend=False,
            plot_bgcolor=C_CARD,
            paper_bgcolor=C_CARD,
            font=dict(color="#FFFFFF"),
            yaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
            xaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("⚠️ 예측 참고사항", unsafe_allow_html=True)
        caveat = model.make_prediction_caveat(result["std"], composition_id=None)
        st.info(caveat)

        comp_o = comp_for_pred["O"]
        comp_f = comp_for_pred["F"]
        comp_oh = comp_for_pred["OH"]
        is_f_rich_like_c5 = comp_f >= 0.4 and comp_o <= 0.6 and comp_oh <= 0.2
        if is_f_rich_like_c5:
            st.warning(
                "⚠️ F-rich 조성(O:F 비율이 높은 영역)에 대한 예측입니다.\n"
                "Leave-One-Out 교차검증 결과, C5(O:F=50:50)와 유사한 이 영역에서는\n"
                "예측 오차가 크게 나타날 수 있습니다 (CO₂ LOO 오차는 최대 0.40 eV).\n"
                "이 예측은 특히 참고용이며, 실제 DFT 계산으로 확인이 필요합니다."
            )

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📥 결과 다운로드", unsafe_allow_html=True)
        download_prediction_csv(result_record)
        st.success("분석 결과가 세션 기록에 저장되었습니다. [다운로드] 메뉴에서 종합 보고서를 받을 수 있습니다.")


def render_comparison():
    st.markdown(section_label("3기체 비교"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        특정 표면 조성에서 세 기체(<strong style="color:#FF6B6B">CO₂</strong>,
        <strong style="color:#7BC6A0">H₂O</strong>, <strong style="color:#FFA500">SO₂</strong>)의
        흡착에너지 예측값을 비교합니다.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("1. 표면 조성 선택", unsafe_allow_html=True)

    col_sel, col_direct = st.columns([1, 1])

    with col_sel:
        st.markdown("**기존 조성 선택**", unsafe_allow_html=True)
        comp_options = get_composition_options()
        selected_comp_id = st.selectbox(
            "조성 선택",
            options=[c[0] for c in comp_options],
            format_func=lambda x: f"{x} — {dict(comp_options)[x]}",
            key="cmp_comp_sel",
        )
        selected_comp = gpr.get_composition_by_id(selected_comp_id)

    with col_direct:
        st.markdown("**직접 입력**", unsafe_allow_html=True)
        d_o = st.number_input("O 분율", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="cmp_do")
        d_f = st.number_input("F 분율", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="cmp_df")
        d_oh = st.number_input("OH 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01, key="cmp_doh")

        direct_comp = {"O": d_o, "F": d_f, "OH": d_oh}
        ok, msg = model.validate_composition(direct_comp)
        if not ok:
            st.error(f"⚠️ 조성 검증 오류: {msg}")

    use_direct = st.toggle("직접 입력 값 사용", value=False, key="cmp_use_direct")

    if use_direct:
        if not ok:
            st.error("직접 입력 조성이 검증되지 않았습니다.")
            st.stop()
        comp_for_pred = direct_comp
        comp_label = f"직접 입력 (O={d_o:.3f}, F={d_f:.3f}, OH={d_oh:.3f})"
    else:
        if selected_comp is None:
            st.error("조성을 선택해주세요.")
            st.stop()
        comp_for_pred = {"O": selected_comp["O"], "F": selected_comp["F"], "OH": selected_comp["OH"]}
        comp_label = f"{selected_comp['name']} ({selected_comp['id']})"

    st.markdown("2. 비교 실행", unsafe_allow_html=True)
    if st.button("⚖️ 3기체 비교 실행", type="primary", key="cmp_run"):
        summary = model.get_data_summary(gpr)
        missing = [g for g in model.VALID_GASES if not summary["per_gas"][g]["model_exists"]]
        if missing:
            st.error(f"다음 기체 모델이 없습니다: {', '.join(missing)}. 데이터를 입력하고 재학습해주세요.")
            st.stop()

        result = model.compare_gases(gpr, comp_for_pred)

        result_record = {
            "composition": comp_for_pred,
            "composition_label": comp_label,
            "predictions": result["predictions"],
            "co2_vs_h2o": result["co2_vs_h2o"],
            "co2_vs_so2": result["co2_vs_so2"],
        }
        add_to_session_history(f"{comp_label} — 3기체 비교", "comparison", result_record)

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📊 3기체 예측 비교", unsafe_allow_html=True)

        pred_data = []
        for gas in model.VALID_GASES:
            p = result["predictions"][gas]
            pred_data.append({
                "기체": gas,
                "예측 흡착에너지 (eV)": f"{p['mean']:.4f}" if p["model_exists"] else "—",
                "Uncertainty (eV)": f"{p['std']:.4f}" if p["model_exists"] else "—",
                "Uncertainty 수준": model.classify_uncertainty_level(p["std"]) if p["model_exists"] else "—",
            })
        pred_df = pd.DataFrame(pred_data)
        st.dataframe(pred_df, use_container_width=True, hide_index=True)

        gas_colors = {"CO2": C_EMERALD, "H2O": C_ACCENT, "SO2": "#FFA500"}
        fig = go.Figure()
        gases = []
        means = []
        stds = []
        colors = []
        for gas in model.VALID_GASES:
            p = result["predictions"][gas]
            if p["model_exists"]:
                gases.append(gas)
                means.append(p["mean"])
                stds.append(p["std"])
                colors.append(gas_colors.get(gas, C_TEXT_SEC))
            else:
                gases.append(gas)
                means.append(0)
                stds.append(0)
                colors.append("lightgray")

        fig.add_trace(go.Bar(
            x=gases,
            y=means,
            error_y=dict(type="data", array=stds, visible=True),
            marker_color=colors,
            name="예측 흡착에너지",
        ))
        st.markdown(
            f'<p style="color:#FFFFFF;font-size:0.9rem;margin-bottom:0.5rem">'
            f'<b>{comp_label}</b> — CO₂·H₂O·SO₂ 세 기체 흡착에너지 비교. '
            f'각 막대는 해당 기체 예측 흡착에너지, 오차막대는 불확실성. '
            f'음수(녹색/파란색): 유리한 흡착, 양수(적색/주황색): 불리한 흡착.</p>',
            unsafe_allow_html=True,
        )
        fig.update_layout(
            title=f"{comp_label} — 3기체 흡착에너지 비교",
            yaxis_title="흡착에너지 (eV)",
            height=450,
            showlegend=False,
            plot_bgcolor=C_CARD,
            paper_bgcolor=C_CARD,
            font=dict(color="#FFFFFF"),
            yaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📐 상대 지표 (실제 선택도 아님)", unsafe_allow_html=True)
        if result["co2_vs_h2o"] is not None:
            co2h2o = result["co2_vs_h2o"]
            st.markdown(f"""
            <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
                padding:1rem;margin-bottom:0.75rem">
                <strong style="color:{C_TEXT}">CO₂ vs H₂O:</strong> {co2h2o:.4f} eV<br>
                <span style="color:{C_TEXT_SEC};font-size:0.85rem">
                (음수 = CO₂ 예측 흡착이 H₂O보다 강함, 양수 = H₂O가 더 강함)
                </span><br>
                <span style="color:{C_TEXT_SEC};font-size:0.8rem">
                ⚠️ 이는 <strong style="color:#FF6B6B">실제 선택도가 아니라</strong> 두 기체의 예측 흡착에너지 차이 기반 상대 지표입니다.
                </span>
            </div>
            """, unsafe_allow_html=True)
        if result["co2_vs_so2"] is not None:
            co2so2 = result["co2_vs_so2"]
            st.markdown(f"""
            <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
                padding:1rem">
                <strong style="color:{C_TEXT}">CO₂ vs SO₂:</strong> {co2so2:.4f} eV<br>
                <span style="color:{C_TEXT_SEC};font-size:0.85rem">
                (음수 = CO₂ 예측 흡착이 SO₂보다 강함, 양수 = SO₂가 더 강함)
                </span><br>
                <span style="color:{C_TEXT_SEC};font-size:0.8rem">
                ⚠️ 이는 <strong style="color:#FF6B6B">실제 선택도가 아니라</strong> 두 기체의 예측 흡착에너지 차이 기반 상대 지표입니다.
                </span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("⚠️ Uncertainty 참고사항", unsafe_allow_html=True)
        for gas in model.VALID_GASES:
            p = result["predictions"][gas]
            if p["model_exists"]:
                st.info(model.make_prediction_caveat(p["std"], composition_id=None))

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📥 결과 다운로드", unsafe_allow_html=True)
        download_comparison_csv(result_record)
        st.success("분석 결과가 세션 기록에 저장되었습니다.")


def render_recommend_promise():
    st.markdown(section_label("유망 조성 추천"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        CO₂ 흡착 강도와 H₂O·SO₂ 대비 상대 지표, 예측 Uncertainty를 함께 고려하여
        CO₂ 포집에 <strong style="color:{C_EMERALD}">유망할 가능성이 있는</strong> 표면 조성을 추천합니다.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("⚙️ 추천 기준 설정 (사이드바에서 조절 가능)", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("선택성 가중치 (w_sel)", st.session_state.get("w_sel", model.DEFAULT_W_SEL))
    with c2:
        st.metric("Uncertainty 페널티 (w_unc)", st.session_state.get("w_unc", model.DEFAULT_W_UNC))
    with c3:
        st.metric("추천 개수 (top_n)", 5)

    st.markdown(f"""
    <div style="font-size:0.8rem;color:{C_TEXT_SEC};line-height:1.5;margin-bottom:1.5rem">
        <strong style="color:{C_TEXT}">점수 계산식:</strong> CO₂ 흡착강도 + 선택성 보정 − Uncertainty 페널티<br>
        • CO₂가 강하게 흡착될수록 높은 점수<br>
        • CO₂가 H₂O·SO₂보다 상대적으로 강하면 보너스 (<strong style="color:{C_EMERALD}">실제 선택도 아님</strong>)<br>
        • Uncertainty(표준편차)가 크면 페널티
    </div>
    """, unsafe_allow_html=True)

    st.markdown("📊 유망 조성 추천 실행", unsafe_allow_html=True)
    top_n = st.number_input("추천 개수", min_value=1, max_value=20, value=5, step=1, key="promise_topn")

    if st.button("⭐ 유망 조성 추천", type="primary", key="promise_run"):
        summary = model.get_data_summary(gpr)
        if not summary["per_gas"]["CO2"]["model_exists"]:
            st.error("CO₂ 모델이 없습니다. 흡착 데이터를 입력하고 재학습해주세요.")
            st.stop()

        results = model.recommend_promising_compositions(
            gpr, top_n=top_n, w_sel=st.session_state.get("w_sel", model.DEFAULT_W_SEL), w_unc=st.session_state.get("w_unc", model.DEFAULT_W_UNC)
        )

        if not results:
            st.warning("추천 결과를 생성할 수 없습니다.")
            st.stop()

        result_record = {
            "type": "promise_recommendation",
            "composition_label": "조성 공간 탐색",
            "w_sel": st.session_state.get("w_sel", model.DEFAULT_W_SEL),
            "w_unc": st.session_state.get("w_unc", model.DEFAULT_W_UNC),
            "top_n": top_n,
            "results": results,
        }
        add_to_session_history(f"유망 조성 추천 (w_sel={st.session_state.get("w_sel", model.DEFAULT_W_SEL)}, w_unc={st.session_state.get("w_unc", model.DEFAULT_W_UNC)}, top_n={top_n})", "promise", result_record)

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📊 추천 결과", unsafe_allow_html=True)

        st.info(model.make_recommendation_caveat(is_promising=True))

        st.warning(
            "⚠️ 추천 결과 해석 시 특별 주의:\n"
            "Leave-One-Out 교차검증에서 C5(O:F=50:50)가 모든 기체에서 최대 예측 오차를 기록했습니다.\n"
            "  - CO₂ LOO 오차: 최대 0.40 eV (C5 실제=+0.2328, 예측=-0.1658)\n"
            "  - H₂O LOO 오차: 최대 0.72 eV\n"
            "  - SO₂ LOO 오차: 최대 1.07 eV\n"
            "C5는 세 기체 흡착에너지가 모두 양수(절대 흡착 약함)이면서,\n"
            "유일하게 CO₂가 H₂O·SO₂보다 상대적으로 유리한(덜 양수) 조성입니다.\n"
            "이 특이한 데이터 포인트의 영향으로 F-rich 조성이 추천 상위에 오를 수 있으며,\n"
            "이 추천의 신뢰도는 LOO-CV 결과를 고려할 때 제한적입니다.\n"
            "본 서비스의 추천은 '잠정적 참고'이며, 실제 DFT 계산으로 확인이 필요합니다."
        )

        rec_data = []
        for r in results:
            rec_data.append({
                "순위": r["rank"],
                "O": f"{r['composition']['O']:.3f}",
                "F": f"{r['composition']['F']:.3f}",
                "OH": f"{r['composition']['OH']:.3f}",
                "CO₂ 예측 (eV)": f"{r['mean_CO2']:.4f}",
                "CO₂ Unc (eV)": f"{r['std_CO2']:.4f}",
                "Unc 수준": r["uncertainty_level"],
                "H₂O 예측 (eV)": f"{r['mean_H2O']:.4f}",
                "SO₂ 예측 (eV)": f"{r['mean_SO2']:.4f}",
                "rel_H₂O": f"{r['rel_h2o']:.4f}",
                "rel_SO₂": f"{r['rel_so2']:.4f}",
                "점수": f"{r['score']:.4f}",
            })
        rec_df = pd.DataFrame(rec_data)
        st.dataframe(rec_df, use_container_width=True, hide_index=True)

        fig = go.Figure()
        labels = [f"#{r['rank']}\nO={r['composition']['O']:.2f}\nF={r['composition']['F']:.2f}" for r in results]
        fig.add_trace(go.Bar(
            x=labels,
            y=[r["mean_CO2"] for r in results],
            error_y=dict(type="data", array=[r["std_CO2"] for r in results], visible=True),
            marker_color=C_EMERALD,
            name="CO₂ 예측 흡착에너지",
        ))
        st.markdown(
            f'<p style="color:#FFFFFF;font-size:0.9rem;margin-bottom:0.5rem">'
            f'<b>유망 조성 추천 (UCB 기반)</b> — 상위 {top_n}개 조성의 CO₂ 예측 흡착에너지. '
            f'UCB 알고리즘으로 탐색(높은 불확실성)과 활용(낮은 에너지) 균형.</p>',
            unsafe_allow_html=True,
        )
        fig.update_layout(
            title=f"상위 {top_n}개 유망 조성 — CO₂ 예측 흡착에너지",
            yaxis_title="흡착에너지 (eV)",
            height=500,
            showlegend=False,
            plot_bgcolor=C_CARD,
            paper_bgcolor=C_CARD,
            font=dict(color="#FFFFFF"),
            yaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📝 각 후보별 해석", unsafe_allow_html=True)
        for r in results:
            with st.expander(f"#{r['rank']} 조성 (O={r['composition']['O']:.3f}, F={r['composition']['F']:.3f}, OH={r['composition']['OH']:.3f})"):
                st.markdown(f"**CO₂ 예측:** {r['mean_CO2']:.4f} ± {r['std_CO2']:.4f} eV ({r['uncertainty_level']} Uncertainty)")
                st.markdown(f"**이유:** {r['reason']}")

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📥 결과 다운로드", unsafe_allow_html=True)
        download_promise_csv(result_record)
        st.success("분석 결과가 세션 기록에 저장되었습니다.")


def render_recommend_dft():
    st.markdown(section_label("DFT 계산 후보 추천"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        모델이 현재 잘 모르는 조성 공간 영역을 찾아, 다음 DFT 계산 대상으로 검토할 조성을 추천합니다.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("⚙️ 추천 기준 설정 (사이드바에서 조절 가능)", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:8px;
            padding:0.75rem;text-align:center">
            <div style="font-size:0.75rem;color:{C_TEXT_SEC};margin-bottom:0.2rem">UCB 계수 (k)</div>
            <div style="font-size:1.3rem;font-weight:800;color:#FF6B6B">{st.session_state.get("k_ucb", model.DEFAULT_K_UCB)}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:8px;
            padding:0.75rem;text-align:center">
            <div style="font-size:0.75rem;color:{C_TEXT_SEC};margin-bottom:0.2rem">Uncertainty 임계값 (eV)</div>
            <div style="font-size:1.3rem;font-weight:800;color:{C_ACCENT}">{st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX)}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="font-size:0.8rem;color:{C_TEXT_SEC};line-height:1.5;margin-bottom:1.5rem">
        <strong style="color:{C_TEXT}">UCB 점수</strong>는 CO₂ 흡착 예측과 Uncertainty를 함께 고려한 탐색 점수입니다.<br>
        k가 클수록 Uncertainty가 큰 조성을 더 적극적으로 탐색합니다.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("📊 DFT 후보 추천 실행", unsafe_allow_html=True)
    top_n = st.number_input("추천 개수", min_value=1, max_value=20, value=5, step=1, key="dft_topn")

    if st.button("🔬 DFT 후보 추천", type="primary", key="dft_run"):
        summary = model.get_data_summary(gpr)
        if not summary["per_gas"]["CO2"]["model_exists"]:
            st.error("CO₂ 모델이 없습니다. 흡착 데이터를 입력하고 재학습해주세요.")
            st.stop()

        ucb_results = model.recommend_next_dft_candidates(gpr, top_n=top_n, k=st.session_state.get("k_ucb", model.DEFAULT_K_UCB))
        unc_results = model.find_high_uncertainty_compositions(gpr, threshold_std=st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX), top_n=top_n)

        result_record = {
            "type": "dft_recommendation",
            "k_ucb": st.session_state.get("k_ucb", model.DEFAULT_K_UCB),
            "threshold_std": st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX),
            "top_n": top_n,
            "ucb_results": ucb_results,
            "unc_results": unc_results,
        }
        add_to_session_history(f"DFT 후보 추천 (k={st.session_state.get("k_ucb", model.DEFAULT_K_UCB)}, threshold={st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX)}, top_n={top_n})", "dft", result_record)

        st.markdown("---", unsafe_allow_html=True)

        st.info(model.make_recommendation_caveat(is_promising=False))

        # 방식 1: UCB
        st.markdown("방식 1: UCB 기반 추천 (탐색 중심)", unsafe_allow_html=True)
        if not ucb_results:
            st.warning("UCB 추천 결과를 생성할 수 없습니다.")
        else:
            ucb_data = []
            for r in ucb_results:
                ucb_data.append({
                    "순위": r["rank"],
                    "O": f"{r['composition']['O']:.3f}",
                    "F": f"{r['composition']['F']:.3f}",
                    "OH": f"{r['composition']['OH']:.3f}",
                    "CO₂ 예측 (eV)": f"{r['mean_CO2']:.4f}",
                    "CO₂ Unc (eV)": f"{r['std_CO2']:.4f}",
                    "Unc 수준": r["uncertainty_level"],
                    "UCB 점수": f"{r['score']:.4f}",
                })
            ucb_df = pd.DataFrame(ucb_data)
            st.dataframe(ucb_df, use_container_width=True, hide_index=True)

            fig = go.Figure()
            labels = [f"#{r['rank']}\nO={r['composition']['O']:.2f}\nF={r['composition']['F']:.2f}" for r in ucb_results]
            fig.add_trace(go.Bar(
                x=labels,
                y=[r["mean_CO2"] for r in ucb_results],
                error_y=dict(type="data", array=[r["std_CO2"] for r in ucb_results], visible=True),
                marker_color="#FF6B6B",
                name="CO₂ 예측값",
            ))
            fig.update_layout(
                title=f"UCB 기반 상위 {top_n}개 DFT 후보 — CO₂ 예측 흡착에너지",
                yaxis_title="흡착에너지 (eV)",
                height=450,
                showlegend=False,
                plot_bgcolor=C_CARD,
                paper_bgcolor=C_CARD,
                font=dict(color="#FFFFFF"),
                yaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            for r in ucb_results:
                with st.expander(f"#{r['rank']} 조성 (O={r['composition']['O']:.3f}, F={r['composition']['F']:.3f}, OH={r['composition']['OH']:.3f})"):
                    st.markdown(f"**CO₂ 예측:** {r['mean_CO2']:.4f} ± {r['std_CO2']:.4f} eV")
                    st.markdown(f"**UCB 점수:** {r['score']:.4f} (k={st.session_state.get("k_ucb", model.DEFAULT_K_UCB)})")
                    st.markdown(f"**이유:** {r['reason']}")

        st.markdown("---", unsafe_allow_html=True)
        st.markdown(f"방식 2: Uncertainty 중심 추천 (임계값 ≥ {st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX)} eV)", unsafe_allow_html=True)

        if not unc_results:
            st.warning("Uncertainty 중심 추천 결과를 생성할 수 없습니다. 임계값을 낮춰보세요.")
        else:
            unc_data = []
            for i, r in enumerate(unc_results):
                unc_data.append({
                    "순위": i + 1,
                    "기체": r["gas"],
                    "O": f"{r['composition']['O']:.3f}",
                    "F": f"{r['composition']['F']:.3f}",
                    "OH": f"{r['composition']['OH']:.3f}",
                    "예측 (eV)": f"{r['mean']:.4f}",
                    "std (eV)": f"{r['std']:.4f}",
                    "Unc 수준": r["uncertainty_level"],
                })
            unc_df = pd.DataFrame(unc_data)
            st.dataframe(unc_df, use_container_width=True, hide_index=True)

            fig = go.Figure()
            for gas in model.VALID_GASES:
                gas_results = [r for r in unc_results if r["gas"] == gas]
                if gas_results:
                    fig.add_trace(go.Bar(
                        x=[f"#{i+1}" for i in range(len(gas_results))],
                        y=[r["std"] for r in gas_results],
                        name=gas,
                    ))
            st.markdown(
                '<p style="color:#FFFFFF;font-size:0.9rem;margin-bottom:0.5rem">'
                '<b>Uncertainty 중심 추천</b> — 기체별 예측 표준편차(std) 상위 조성. '
                '높은 std는 모델 불확실성이 큰 영역, DFT 측정 우선순위.</p>',
                unsafe_allow_html=True,
            )
            fig.update_layout(
                title=f"Uncertainty 중심 상위 조성 — 기체별 예측 std",
                yaxis_title="예측 표준편차 (eV)",
                height=400,
                showlegend=True,
                plot_bgcolor=C_CARD,
                paper_bgcolor=C_CARD,
                font=dict(color="#FFFFFF"),
                yaxis=dict(gridcolor=C_BORDER, title=dict(font=dict(color="#FFFFFF")), tickfont=dict(color="#FFFFFF")),
                legend=dict(font=dict(color="#FFFFFF")),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📐 두 방식의 차이", unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background:{C_CARD};border:1px solid {C_BORDER};border-radius:10px;
            padding:1rem;font-size:0.9rem;color:{C_TEXT_SEC}">
            | 기준 | UCB 방식 | Uncertainty 중심 방식 |
            |------|----------|---------------------|
            | 점수 | −mean_CO₂ + k×std_CO₂ | std (순수 Uncertainty) |
            | 초점 | 흡착 잠재력 + Uncertainty | Uncertainty만 |
            | 상위 결과 | 흡착이 어느 정도 강하게 예측되면서도 불확실한 지점 | 흡착 강도와 무관하게 '모델이 모르는 지점' |
            | 용도 | 탐색 + 약간의 활용 균형 | 순수 탐색 (모델 개선용) |
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---", unsafe_allow_html=True)
        st.markdown("📥 결과 다운로드", unsafe_allow_html=True)
        download_dft_csv(result_record)
        st.success("분석 결과가 세션 기록에 저장되었습니다.")


def render_download():
    st.markdown(section_label("다운로드"), unsafe_allow_html=True)
    st.markdown(f"""
    <p style="font-size:1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:1.5rem;max-width:700px">
        현재 세션에서 수행한 분석 결과를 다운로드할 수 있습니다.
    </p>
    """, unsafe_allow_html=True)

    if not st.session_state.analysis_results:
        st.warning("현재 세션에서 수행한 분석이 없습니다. 먼저 기능을 실행해주세요.")
        st.info("사이드바에서 기능을 선택하고 실행하면 here에 기록이 쌓입니다.")
    else:
        st.markdown("📋 세션 분석 기록", unsafe_allow_html=True)

        for i, entry in enumerate(st.session_state.analysis_results):
            with st.expander(f"{i+1}. {entry['title']} ({entry['timestamp']})"):
                st.markdown(f"**유형:** {entry['type']}")
                st.markdown(f"**시간:** {entry['timestamp']}")
                if entry["type"] == "prediction":
                    r = entry["data"]
                    st.markdown(f"- 조성: {r['composition_label']}")
                    st.markdown(f"- 기체: {r['gas']}")
                    st.markdown(f"- 예측값: {r['mean']:.4f} ± {r['std']:.4f} eV")
                    st.markdown(f"- Uncertainty 수준: {r['uncertainty_level']}")
                elif entry["type"] == "comparison":
                    r = entry["data"]
                    st.markdown(f"- 조성: {r['composition_label']}")
                    for gas in model.VALID_GASES:
                        p = r["predictions"][gas]
                        if p["model_exists"]:
                            st.markdown(f"- {gas}: {p['mean']:.4f} ± {p['std']:.4f} eV")
                elif entry["type"] == "promise":
                    r = entry["data"]
                    st.markdown(f"- 가중치: w_sel={r['w_sel']}, w_unc={r['w_unc']}")
                    st.markdown(f"- 추천 개수: {r['top_n']}")
                    st.markdown(f"- 후보 수: {len(r['results'])}")
                elif entry["type"] == "dft":
                    r = entry["data"]
                    st.markdown(f"- k(UCB): {r['k_ucb']}, threshold: {r['threshold_std']}")
                    st.markdown(f"- UCB 후보: {len(r['ucb_results'])}개, Uncertainty 후보: {len(r['unc_results'])}개")

        st.markdown("---", unsafe_allow_html=True)

        st.markdown("📄 개별 결과 다운로드", unsafe_allow_html=True)

        has_pred = any(e["type"] == "prediction" for e in st.session_state.analysis_results)
        has_cmp = any(e["type"] == "comparison" for e in st.session_state.analysis_results)
        has_promise = any(e["type"] == "promise" for e in st.session_state.analysis_results)
        has_dft = any(e["type"] == "dft" for e in st.session_state.analysis_results)

        dl_cols = st.columns(4)
        if has_pred:
            with dl_cols[0]:
                st.download_button(
                    "🔮 예측 결과 CSV",
                    lambda: generate_prediction_csv(st.session_state.analysis_results),
                    file_name="prediction_results.csv",
                    mime="text/csv",
                )
        if has_cmp:
            with dl_cols[1]:
                st.download_button(
                    "⚖️ 비교 결과 CSV",
                    lambda: generate_comparison_csv(st.session_state.analysis_results),
                    file_name="comparison_results.csv",
                    mime="text/csv",
                )
        if has_promise:
            with dl_cols[2]:
                st.download_button(
                    "⭐ 유망 조성 CSV",
                    lambda: generate_promise_csv(st.session_state.analysis_results),
                    file_name="promise_recommendations.csv",
                    mime="text/csv",
                )
        if has_dft:
            with dl_cols[3]:
                st.download_button(
                    "🔬 DFT 후보 CSV",
                    lambda: generate_dft_csv(st.session_state.analysis_results),
                    file_name="dft_candidates.csv",
                    mime="text/csv",
                )

        st.markdown("---", unsafe_allow_html=True)

        st.markdown("📑 종합 보고서 (HTML)", unsafe_allow_html=True)
        st.markdown(f"""
        <p style="font-size:0.95rem;color:{C_TEXT_SEC};line-height:1.6">
            현재 세션의 모든 분석 결과를 하나의 HTML 보고서로 다운로드합니다.
        </p>
        """, unsafe_allow_html=True)

        if st.button("📑 종합 보고서 다운로드", type="primary"):
            html_content = generate_comprehensive_report(st.session_state.analysis_results)
            st.download_button(
                label="📑 보고서 다운로드 (HTML)",
                data=html_content,
                file_name=f"co2-mxene-report-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.html",
                mime="text/html",
            )


# ============================================================
# CSV 다운로드 헬퍼 함수
# ============================================================

def download_prediction_csv(record):
    df = pd.DataFrame([{
        "조성": record["composition_label"],
        "기체": record["gas"],
        "예측 흡착에너지 (eV)": record["mean"],
        "Uncertainty (eV)": record["std"],
        "Uncertainty 수준": record["uncertainty_level"],
        "timestamp": record.get("timestamp", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    }])
    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        "🔮 예측 결과 CSV 다운로드",
        data=csv,
        file_name=f"prediction_{record['gas']}_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
        mime="text/csv",
    )


def download_comparison_csv(record):
    rows = []
    for gas in model.VALID_GASES:
        p = record["predictions"][gas]
        rows.append({
            "조성": record["composition_label"],
            "기체": gas,
            "예측 흡착에너지 (eV)": p["mean"] if p["model_exists"] else None,
            "Uncertainty (eV)": p["std"] if p["model_exists"] else None,
            "Uncertainty 수준": model.classify_uncertainty_level(p["std"]) if p["model_exists"] else None,
            "co2_vs_h2o (eV)": record["co2_vs_h2o"],
            "co2_vs_so2 (eV)": record["co2_vs_so2"],
        })
    df = pd.DataFrame(rows)
    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        "⚖️ 비교 결과 CSV 다운로드",
        data=csv,
        file_name=f"comparison_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
        mime="text/csv",
    )


def download_dft_csv(record):
    rows = []
    # 방식 1: UCB 추천 결과
    for r in record.get("ucb_results", []):
        rows.append({
            "방식": "UCB",
            "k": record.get("k_ucb", st.session_state.get("k_ucb", model.DEFAULT_K_UCB)),
            "순위": r["rank"],
            "O": r["composition"]["O"],
            "F": r["composition"]["F"],
            "OH": r["composition"]["OH"],
            "CO₂ 예측 (eV)": r["mean_CO2"],
            "CO₂ Unc (eV)": r["std_CO2"],
            "Unc 수준": r["uncertainty_level"],
            "UCB 점수": r["score"],
        })
    # 방식 2: Uncertainty 중심 추천 결과
    for r in record.get("unc_results", []):
        rows.append({
            "방식": "Uncertainty 중심",
            "threshold": record.get("threshold_std", st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX)),
            "순위": r.get("rank", len(rows) + 1),
            "기체": r["gas"],
            "O": r["composition"]["O"],
            "F": r["composition"]["F"],
            "OH": r["composition"]["OH"],
            "예측 (eV)": r["mean"],
            "std (eV)": r["std"],
            "Unc 수준": r["uncertainty_level"],
        })
    if rows:
        df = pd.DataFrame(rows)
        csv = df.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            "🔬 DFT 후보 CSV 다운로드",
            data=csv,
            file_name=f"dft_rec_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
            mime="text/csv",
        )
    else:
        st.warning("다운로드할 DFT 추천 결과가 없습니다.")


def download_promise_csv(record):
    rows = []
    for r in record["results"]:
        rows.append({
            "순위": r["rank"],
            "O": r["composition"]["O"],
            "F": r["composition"]["F"],
            "OH": r["composition"]["OH"],
            "CO₂ 예측 (eV)": r["mean_CO2"],
            "CO₂ Unc (eV)": r["std_CO2"],
            "Unc 수준": r["uncertainty_level"],
            "H₂O 예측 (eV)": r["mean_H2O"],
            "SO₂ 예측 (eV)": r["mean_SO2"],
            "rel_H₂O (eV)": r["rel_h2o"],
            "rel_SO₂ (eV)": r["rel_so2"],
            "점수": r["score"],
            "가중치_w_sel": record.get("w_sel", st.session_state.get("w_sel", model.DEFAULT_W_SEL)),
            "가중치_w_unc": record.get("w_unc", st.session_state.get("w_unc", model.DEFAULT_W_UNC)),
        })
    df = pd.DataFrame(rows)
    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(
        "⭐ 유망 조성 CSV 다운로드",
        data=csv,
        file_name=f"promise_rec_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
        mime="text/csv",
    )


def generate_prediction_csv(all_results):
    rows = []
    for e in all_results:
        if e["type"] == "prediction":
            r = e["data"]
            rows.append({
                "timestamp": e["timestamp"],
                "조성": r["composition_label"],
                "기체": r["gas"],
                "예측 흡착에너지 (eV)": r["mean"],
                "Uncertainty (eV)": r["std"],
                "Uncertainty 수준": r["uncertainty_level"],
            })
    if rows:
        return pd.DataFrame(rows).to_csv(index=False, encoding="utf-8-sig")
    return "timestamp,composition,gas,mean,std,uncertainty_level\n"


def generate_comparison_csv(all_results):
    rows = []
    for e in all_results:
        if e["type"] == "comparison":
            r = e["data"]
            for gas in model.VALID_GASES:
                p = r["predictions"][gas]
                rows.append({
                    "timestamp": e["timestamp"],
                    "조성": r["composition_label"],
                    "기체": gas,
                    "예측 흡착에너지 (eV)": p["mean"] if p["model_exists"] else "",
                    "Uncertainty (eV)": p["std"] if p["model_exists"] else "",
                    "co2_vs_h2o (eV)": r["co2_vs_h2o"] if r["co2_vs_h2o"] is not None else "",
                    "co2_vs_so2 (eV)": r["co2_vs_so2"] if r["co2_vs_so2"] is not None else "",
                })
    if rows:
        return pd.DataFrame(rows).to_csv(index=False, encoding="utf-8-sig")
    return "timestamp,composition,gas,mean,std,co2_vs_h2o,co2_vs_so2\n"


def generate_promise_csv(all_results):
    rows = []
    for e in all_results:
        if e["type"] == "promise":
            r = e["data"]
            for rec in r["results"]:
                rows.append({
                    "timestamp": e["timestamp"],
                    "순위": rec["rank"],
                    "O": rec["composition"]["O"],
                    "F": rec["composition"]["F"],
                    "OH": rec["composition"]["OH"],
                    "CO₂ 예측 (eV)": rec["mean_CO2"],
                    "CO₂ Unc (eV)": rec["std_CO2"],
                    "Unc 수준": rec["uncertainty_level"],
                    "H₂O 예측 (eV)": rec["mean_H2O"],
                    "SO₂ 예측 (eV)": rec["mean_SO2"],
                    "rel_H₂O": rec["rel_h2o"],
                    "rel_SO₂": rec["rel_so2"],
                    "점수": rec["score"],
                    "w_sel": r.get("w_sel", st.session_state.get("w_sel", model.DEFAULT_W_SEL)),
                    "w_unc": r.get("w_unc", st.session_state.get("w_unc", model.DEFAULT_W_UNC)),
                })
    if rows:
        return pd.DataFrame(rows).to_csv(index=False, encoding="utf-8-sig")
    return "rank,O,F,OH,mean_CO2,std_CO2,uncertainty_level,mean_H2O,mean_SO2,rel_h2o,rel_so2,score,w_sel,w_unc\n"


def generate_dft_csv(all_results):
    rows = []
    for e in all_results:
        if e["type"] == "dft":
            r = e["data"]
            for rec in r["ucb_results"]:
                rows.append({
                    "timestamp": e["timestamp"],
                    "방식": "UCB",
                    "k": r.get("k", r.get("k_ucb", e["data"]["k_ucb"])),
                    "순위": rec["rank"],
                    "O": rec["composition"]["O"],
                    "F": rec["composition"]["F"],
                    "OH": rec["composition"]["OH"],
                    "CO₂ 예측 (eV)": rec["mean_CO2"],
                    "CO₂ Unc (eV)": rec["std_CO2"],
                    "Unc 수준": rec["uncertainty_level"],
                    "UCB 점수": rec["score"],
                })
            for rec in r["unc_results"]:
                rows.append({
                    "timestamp": e["timestamp"],
                    "방식": "Uncertainty 중심",
                    "threshold": r.get("threshold_std", st.session_state.get("threshold_std", model.UNCERTAINTY_LOW_MAX)),
                    "순위": rec.get("rank", rows.count({"방식": "Uncertainty 중심"}) + 1),
                    "기체": rec["gas"],
                    "O": rec["composition"]["O"],
                    "F": rec["composition"]["F"],
                    "OH": rec["composition"]["OH"],
                    "예측 (eV)": rec["mean"],
                    "std (eV)": rec["std"],
                    "Unc 수준": rec["uncertainty_level"],
                })
    if rows:
        return pd.DataFrame(rows).to_csv(index=False, encoding="utf-8-sig")
    return "method,rank,O,F,OH,mean,std,uncertainty_level\n"


# ============================================================
# 종합 보고서 생성
# ============================================================

def generate_comprehensive_report(all_results):
    now = datetime.datetime.now().strftime("%Y년 %m월 %d일 %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>REACT — CO₂ MXene 분석 보고서</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px; color: #F4F7F4; background: #031A17; }}
h1 {{ color: #B5F36D; border-bottom: 2px solid #B5F36D; padding-bottom: 10px; }}
h2 {{ color: #7BC6A0; margin-top: 30px; }}
table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
th, td {{ border: 1px solid rgba(120,210,160,0.3); padding: 8px 12px; text-align: center; color: #F4F7F4; }}
th {{ background-color: #1D3D36; color: #B5F36D; }}
tr:nth-child(even) {{ background-color: #0D2924; }}
.info {{ background-color: #0D2924; border-left: 4px solid #B5F36D; padding: 12px; margin: 15px 0; color: #AABAB3; }}
.warning {{ background-color: #0D2924; border-left: 4px solid #FF6B6B; padding: 12px; margin: 15px 0; color: #AABAB3; }}
.meta {{ color: #AABAB3; font-size: 0.9em; margin-bottom: 20px; }}
</style>
</head>
<body>

<h1>🌍 REACT — CO₂ MXene 탐색기 분석 보고서</h1>
<p class="meta">생성 일시: {now}<br>
서비스: DFT 계산 결과 기반 GPR 흡착에너지 예측 웹 서비스<br>
⚠️ 이 보고서의 모든 예측값은 참고용이며, DFT 계산을 대체하지 않습니다.</p>

<h2>📊 데이터 현황</h2>
<table>
<tr><th>항목</th><th>값</th></tr>
<tr><td>정의된 조성 수</td><td>{model.get_data_summary(gpr)['compositions_count']}개</td></tr>
<tr><td>총 데이터 행</td><td>{model.get_data_summary(gpr)['total_rows']}행</td></tr>
<tr><td>수치 입력 행</td><td>{model.get_data_summary(gpr)['filled_rows']}행</td></tr>
<tr><td>기체 목록</td><td>{', '.join(model.VALID_GASES)}</td></tr>
</table>

<h2>📝 분석 결과 요약</h2>
<p>총 <b>{len(all_results)}건</b>의 분석이 수행되었습니다.</p>
"""

    for i, entry in enumerate(all_results):
        html += f"""
<h2>{i+1}. {entry['title']}</h2>
<p><b>유형:</b> {entry['type']} | <b>수행 시간:</b> {entry['timestamp']}</p>
"""
        if entry["type"] == "prediction":
            r = entry["data"]
            html += f"""
<div class="info">
<p><b>조성:</b> {r['composition_label']}</p>
<p><b>기체:</b> {r['gas']}</p>
<p><b>예측 흡착에너지:</b> {r['mean']:.4f} ± {r['std']:.4f} eV</p>
<p><b>Uncertainty 수준:</b> {r['uncertainty_level']}</p>
</div>
<div class="warning">{r['caveat']}</div>
"""
        elif entry["type"] == "comparison":
            r = entry["data"]
            html += f"""
<div class="info">
<p><b>조성:</b> {r['composition_label']}</p>
<table>
<tr><th>기체</th><th>예측 흡착에너지 (eV)</th><th>Uncertainty (eV)</th><th>수준</th></tr>
"""
            for gas in model.VALID_GASES:
                p = r["predictions"][gas]
                if p["model_exists"]:
                    html += f"<tr><td>{gas}</td><td>{p['mean']:.4f}</td><td>{p['std']:.4f}</td><td>{model.classify_uncertainty_level(p['std'])}</td></tr>"
                else:
                    html += f"<tr><td>{gas}</td><td>—</td><td>—</td><td>모델 없음</td></tr>"
            html += "</table>"
            if r["co2_vs_h2o"] is not None:
                html += f"<p><b>CO₂ vs H₂O:</b> {r['co2_vs_h2o']:.4f} eV (음수: CO₂ 예측 흡착이 더 강함)</p>"
            if r["co2_vs_so2"] is not None:
                html += f"<p><b>CO₂ vs SO₂:</b> {r['co2_vs_so2']:.4f} eV (음수: CO₂ 예측 흡착이 더 강함)</p>"
            html += """
<div class="warning">
⚠️ 위 상대 지표는 실제 선택도가 아니라 두 기체의 예측 흡착에너지 차이 기반 상대 지표입니다.
</div>
"""
            html += "<div class='warning'><strong>Uncertainty 참고사항:</strong><ul>"
            for gas in model.VALID_GASES:
                p = r["predictions"][gas]
                if p["model_exists"]:
                    html += f"<li>{gas}: {model.make_prediction_caveat(p['std'], composition_id=None)}</li>"
            html += "</ul></div>"
        elif entry["type"] == "promise":
            r = entry["data"]
            html += f"""
<div class="warning">{model.make_recommendation_caveat(is_promising=True)}</div>
<p><b>가중치:</b> w_sel = {r['w_sel']}, w_unc = {r['w_unc']} | <b>추천 개수:</b> {r['top_n']}</p>
<table>
<tr><th>순위</th><th>O</th><th>F</th><th>OH</th><th>CO₂ 예측 (eV)</th><th>CO₂ Unc</th><th>Unc 수준</th><th>H₂O 예측</th><th>SO₂ 예측</th><th>rel_H₂O</th><th>rel_SO₂</th><th>점수</th></tr>
"""
            for rec in r["results"]:
                html += f"<tr><td>{rec['rank']}</td><td>{rec['composition']['O']:.3f}</td><td>{rec['composition']['F']:.3f}</td><td>{rec['composition']['OH']:.3f}</td><td>{rec['mean_CO2']:.4f}</td><td>{rec['std_CO2']:.4f}</td><td>{rec['uncertainty_level']}</td><td>{rec['mean_H2O']:.4f}</td><td>{rec['mean_SO2']:.4f}</td><td>{rec['rel_h2o']:.4f}</td><td>{rec['rel_so2']:.4f}</td><td>{rec['score']:.4f}</td></tr>"
            html += "</table>"
            for rec in r["results"]:
                html += f"<p><b>#{rec['rank']} 해석:</b> {rec['reason']}</p>"
        elif entry["type"] == "dft":
            r = entry["data"]
            html += f"""
<div class="warning">{model.make_recommendation_caveat(is_promising=False)}</div>
<p><b>UCB 계수 k:</b> {r['k_ucb']} | <b>Uncertainty 임계값:</b> {r['threshold_std']} eV</p>

<h3>방식 1: UCB 기반 추천</h3>
<table>
<tr><th>순위</th><th>O</th><th>F</th><th>OH</th><th>CO₂ 예측 (eV)</th><th>CO₂ Unc</th><th>Unc 수준</th><th>UCB 점수</th></tr>
"""
            for rec in r["ucb_results"]:
                html += f"<tr><td>{rec['rank']}</td><td>{rec['composition']['O']:.3f}</td><td>{rec['composition']['F']:.3f}</td><td>{rec['composition']['OH']:.3f}</td><td>{rec['mean_CO2']:.4f}</td><td>{rec['std_CO2']:.4f}</td><td>{rec['uncertainty_level']}</td><td>{rec['score']:.4f}</td></tr>"
            html += "</table>"
            for rec in r["ucb_results"]:
                html += f"<p><b>#{rec['rank']} 해석:</b> {rec['reason']}</p>"

            html += """
<h3>방식 2: Uncertainty 중심 추천</h3>
<table>
<tr><th>순위</th><th>기체</th><th>O</th><th>F</th><th>OH</th><th>예측 (eV)</th><th>std (eV)</th><th>Unc 수준</th></tr>
"""
            for j, rec in enumerate(r["unc_results"]):
                html += f"<tr><td>{j+1}</td><td>{rec['gas']}</td><td>{rec['composition']['O']:.3f}</td><td>{rec['composition']['F']:.3f}</td><td>{rec['composition']['OH']:.3f}</td><td>{rec['mean']:.4f}</td><td>{rec['std']:.4f}</td><td>{rec['uncertainty_level']}</td></tr>"
            html += "</table>"

    html += """
<hr style="margin-top: 40px; border-color: rgba(120,210,160,0.2);">
<p style="color: #AABAB3; font-size: 0.85em;">
<b>면책 문구:</b> 이 보고서의 모든 예측값과 추천은 현재 학습 데이터(기체별 7개 조성) 기반으로 계산되었으며,
실제 DFT 계산 결과 및 실험 결과와 다를 수 있습니다.
이 서비스는 DFT 계산을 대체하지 않으며, 소재 탐색의 보조 도구로 활용해야 합니다.
데이터가 추가되면 모델 재학습 후 결과가 달라질 수 있습니다.
</p>
</body>
</html>
"""
    return html


# ============================================================
# 화면 렌더링 (함수 정의 후 호출)
# ============================================================

if menu_key == "home":
    render_home()
elif menu_key == "data":
    render_data_management()
elif menu_key == "model_status":
    render_model_status()
elif menu_key == "predict":
    render_prediction()
elif menu_key == "compare":
    render_comparison()
elif menu_key == "recommend_promise":
    render_recommend_promise()
elif menu_key == "recommend_dft":
    render_recommend_dft()
elif menu_key == "download":
    render_download()
