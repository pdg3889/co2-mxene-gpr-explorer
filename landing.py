"""
landing.py - CO2 MXene Scout 랜딩페이지
"""

import streamlit as st
import base64

# === 컬러 (다크 사이언티스트 테마) ===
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
# URL_DASHBOARD = "http://localhost:8501"  # 사용 안 함 (내부 전환)


def svg_badge(text, color):
    """배지 - 텍스트와 색상을 받아 배지 SVG 반환"""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 32" width="240" height="32">
  <rect x="0.5" y="0.5" width="239" height="31" rx="16" fill="{color}"/>
  <text x="120" y="22" font-family="-apple-system, BlinkMacSystemFont, sans-serif" font-size="14" font-weight="600" fill="#F4F7F4" text-anchor="middle">
    {text}
    </text>
  </svg>'''
    return svg


def svg_database():
    """데이터베이스 아이콘"""
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <ellipse cx="12" cy="5" rx="9" ry="3"/>
  <path d="M3 5v14c0 1.66 4.03 3 9 3s9-1.34 9-3V5"/>
  </svg>'''


def svg_hero_viz_dark():
    """히어로 영역 과학 시각화 SVG"""
def svg_hero_viz_dark():
    """히어로 영역 과학 시각화 SVG - CO2 포집 소재 탐색 플랫폼"""
    return '''<svg viewBox="0 0 400 350" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg-glow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1D3D36"/>
      <stop offset="50%" stop-color="#0D2924"/>
      <stop offset="100%" stop-color="#08251F"/>
    </linearGradient>
    <radialGradient id="emerald-glow" cx="30%" cy="40%" r="60%">
      <stop offset="0%" stop-color="#B5F36D" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#B5F36D" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="surface-grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#264D3F"/>
      <stop offset="100%" stop-color="#1D3D36"/>
    </linearGradient>
  </defs>

  <!-- 배경 -->
  <rect width="400" height="350" fill="url(#bg-glow)" rx="16"/>
  <rect width="400" height="350" fill="url(#emerald-glow)" opacity="0.6"/>

  <!-- === 좌측: MXene 표면 구조 + CO2 분자 === -->
  <!-- 표면 층 (MXene - 여러 원자층) -->
  <g>
    <!-- 바닥 기판 -->
    <rect x="20" y="250" width="180" height="60" rx="4" fill="#0D2924" stroke="rgba(120,210,160,0.15)" stroke-width="1"/>
    <text x="30" y="278" font-size="7" fill="rgba(165,171,179,0.7)" font-family="monospace">Substrate</text>

    <!-- MXene 표면 층 (원자 배열로 표현) -->
    <rect x="20" y="180" width="180" height="65" rx="4" fill="url(#surface-grad)" stroke="rgba(181,243,109,0.2)" stroke-width="1"/>

    <!-- 원자 배열 (육각형 패킹 느낌) -->
    <circle cx="45"  cy="200" r="4" fill="#4FC3F7"/>
    <circle cx="65"  cy="200" r="4" fill="#B5F36D"/>
    <circle cx="85"  cy="200" r="4" fill="#4A90D9"/>
    <circle cx="105" cy="200" r="4" fill="#4FC3F7"/>
    <circle cx="125" cy="200" r="4" fill="#B5F36D"/>
    <circle cx="145" cy="200" r="4" fill="#4A90D9"/>
    <circle cx="165" cy="200" r="4" fill="#4FC3F7"/>

    <circle cx="55"  cy="215" r="4" fill="#B5F36D"/>
    <circle cx="75"  cy="215" r="4" fill="#4FC3F7"/>
    <circle cx="95"  cy="215" r="4" fill="#B5F36D"/>
    <circle cx="115" cy="215" r="4" fill="#4A90D9"/>
    <circle cx="135" cy="215" r="4" fill="#4FC3F7"/>
    <circle cx="155" cy="215" r="4" fill="#B5F36D"/>

    <circle cx="45"  cy="230" r="4" fill="#4A90D9"/>
    <circle cx="65"  cy="230" r="4" fill="#4FC3F7"/>
    <circle cx="85"  cy="230" r="4" fill="#B5F36D"/>
    <circle cx="105" cy="230" r="4" fill="#4A90D9"/>
    <circle cx="125" cy="230" r="4" fill="#4FC3F7"/>
    <circle cx="145" cy="230" r="4" fill="#B5F36D"/>
    <circle cx="165" cy="230" r="4" fill="#4A90D9"/>

    <!-- 표면 조성 라벨 -->
    <text x="30" y="194" font-size="6.5" fill="{C_EMERALD}" font-family="monospace" font-weight="bold">MXene Surface</text>
    <text x="30" y="244" font-size="6" fill="rgba(165,171,179,0.8)" font-family="monospace">(O/F/OH composition)</text>
  </g>

  <!-- CO2 분자 (표면에 접근 중) -->
  <g>
    <!-- CO2: O=C=O 선형 구조 -->
    <circle cx="130" cy="155" r="7" fill="#4FC3F7" opacity="0.9"/>
    <line x1="130" y1="155" x2="155" y2="155" stroke="#B5F36D" stroke-width="2.5"/>
    <circle cx="160" cy="155" r="7" fill="#4FC3F7" opacity="0.9"/>

    <!-- CO2 라벨 -->
    <text x="125" y="144" font-size="7" fill="{C_EMERALD}" font-family="sans-serif" font-weight="bold">CO2</text>

    <!-- 점선: 접근 경로 -->
    <line x1="145" y1="165" x2="145" y2="185" stroke="rgba(181,243,109,0.3)" stroke-width="1" stroke-dasharray="3,2"/>
  </g>

  <!-- === 우측 상단: DFT -> AI -> Prediction 플로우 === -->
  <g>
    <!-- 플로우 박스 -->
    <rect x="220" y="30" width="165" height="120" rx="8" fill="#0D2924" stroke="rgba(120,210,160,0.15)" stroke-width="1"/>

    <!-- 단계 1: DFT 계산 -->
    <circle cx="240" cy="55" r="14" fill="rgba(79,195,247,0.15)" stroke="#4FC3F7" stroke-width="1"/>
    <text x="240" y="59" font-size="10" fill="#4FC3F7" font-family="monospace" text-anchor="middle">DFT</text>
    <text x="270" y="52" font-size="7" fill="{C_TEXT}" font-family="sans-serif" font-weight="bold">DFT 계산</text>
    <text x="270" y="63" font-size="6" fill="rgba(165,171,179,0.8)" font-family="sans-serif">흡착 에너지 데이터</text>

    <!-- 화살표 1->2 -->
    <line x1="268" y1="62" x2="290" y2="62" stroke="rgba(181,243,109,0.4)" stroke-width="1.5"/>
    <polygon points="290,59 295,62 290,65" fill="rgba(181,243,109,0.4)"/>

    <!-- 단계 2: AI (GPR) -->
    <circle cx="308" cy="55" r="14" fill="rgba(181,243,109,0.15)" stroke="{C_EMERALD}" stroke-width="1"/>
    <text x="308" y="52" font-size="8" fill="{C_EMERALD}" font-family="monospace" text-anchor="middle" font-weight="bold">GPR</text>
    <text x="285" y="80" font-size="7" fill="{C_TEXT}" font-family="sans-serif" font-weight="bold">AI 예측 모델</text>
    <text x="285" y="90" font-size="6" fill="rgba(165,171,179,0.8)" font-family="sans-serif">Gaussian Process Regression</text>

    <!-- 화살표 2->3 -->
    <line x1="315" y1="65" x2="340" y2="85" stroke="rgba(181,243,109,0.4)" stroke-width="1.5"/>
    <polygon points="337,82 342,85 337,88" fill="rgba(181,243,109,0.4)"/>

    <!-- 단계 3: Prediction 결과 -->
    <rect x="325" y="90" width="55" height="25" rx="4" fill="{C_CARD}" stroke="{C_EMERALD}" stroke-width="1"/>
    <text x="352" y="106" font-size="7" fill="{C_TEXT}" font-family="monospace" text-anchor="middle">ΔE pred.</text>

    <!-- 작은 그래프 (예측 불확실성) -->
    <line x1="230" y1="105" x2="260" y2="105" stroke="rgba(120,210,160,0.2)" stroke-width="1"/>
    <polyline points="232,105 237,100 242,103 247,97 252,100 257,95" fill="none" stroke="{C_EMERALD}" stroke-width="1.5"/>
  </g>

  <!-- === 중앙 하단: 기체별 에너지 비교 (미니 바 차트) === -->
  <g>
    <rect x="20" y="295" width="360" height="45" rx="6" fill="#0D2924" stroke="rgba(120,210,160,0.12)" stroke-width="1"/>

    <!-- CO2 막대 -->
    <rect x="50" y="315" width="60" height="20" rx="3" fill="rgba(79,195,247,0.6)"/>
    <text x="55" y="340" font-size="7" fill="{C_TEXT}" font-family="sans-serif" font-weight="bold">CO2</text>
    <text x="115" y="340" font-size="6.5" fill="{C_EMERALD}" font-family="monospace">-0.84 eV</text>

    <!-- H2O 막대 -->
    <rect x="160" y="322" width="60" height="13" rx="3" fill="rgba(124,198,160,0.5)"/>
    <text x="165" y="340" font-size="7" fill="{C_TEXT}" font-family="sans-serif" font-weight="bold">H2O</text>
    <text x="225" y="340" font-size="6.5" fill="{C_TEXT_SEC}" font-family="monospace">-0.42 eV</text>

    <!-- SO2 막대 -->
    <rect x="270" y="310" width="60" height="25" rx="3" fill="rgba(255,100,100,0.4)"/>
    <text x="275" y="340" font-size="7" fill="{C_TEXT}" font-family="sans-serif" font-weight="bold">SO2</text>
    <text x="335" y="340" font-size="6.5" fill="{C_TEXT_SEC}" font-family="monospace">-1.12 eV</text>
  </g>

  <!-- 상단 라벨 -->
  <text x="20" y="22" font-size="7" fill="{C_EMERALD}" font-family="monospace" font-weight="bold" letter-spacing="1">CO2 CAPTURE · MXENE DISCOVERY</text>

</svg>''' 


def _img_tag(svg_text: str) -> str:
    """SVG 텍스트를 img 태그로 변환"""
    encoded = base64.b64encode(svg_text.encode('utf-8')).decode('ascii')
    return f'<img src="data:image/svg+xml;base64,{encoded}" alt="Visualization" style="width:100%;height:auto;display:block">'


def svg_linear():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
  </svg>'''


def svg_compass():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <circle cx="12" cy="12" r="10"/>
  <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>
  </svg>'''


def svg_target():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <circle cx="12" cy="12" r="10"/>
  <circle cx="12" cy="12" r="6"/>
  <circle cx="12" cy="12" r="2"/>
  </svg>'''


def svg_lightbulb():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <path d="M9 18h6"/>
  <path d="M10 22h4"/>
  <path d="M15.09 14c.18-.98.65-1.76 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.65 4.65 0 0 1 8.91 14"/>
  </svg>'''


def svg_clock():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <circle cx="12" cy="12" r="10"/>
  <polyline points="12 6 12 12 16 14"/>
  </svg>'''


def svg_magnet():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <path d="M12 2v20"/>
  <path d="M6 8l6-4 6 4"/>
  <path d="M6 16l6 4 6-4"/>
  </svg>'''


def svg_tree():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
  <path d="M12 2L4 7l8 5 8-5-8-5z"/>
  <path d="M4 7l8 5 8-5"/>
  <path d="M12 22L4 17l8 5 8-5-8-5z"/>
  <path d="M4 17l8 5 8-5"/>
  </svg>'''


def svg_cross():
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#FF6B6B" stroke-width="1.5">
  <circle cx="12" cy="12" r="10"/>
  <line x1="16.5" y1="16.5" x2="19" y2="19"/>
  <line x1="7.5" y1="7.5" x2="10" y2="10"/>
  <line x1="7.5" y1="16.5" x2="10" y2="19"/>
  <line x1="16.5" y1="7.5" x2="19" y2="10"/>
  </svg>'''
# ============================================================
# CSS Injection
# ============================================================
def inject_css():
    st.markdown(f"""
<style>
/* === Streamlit 컨테이너 오버라이드 === */
#root, .stApp, .stAppViewContainer, .appview-container, .main, html, body {{
    background: {C_BG} !important;
    background-color: {C_BG} !important;
    color: {C_TEXT} !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
}}
.stMarkdown, .st-emotion-cache-1v0fnbn, .element-container {{
    background: transparent !important;
}}
/* === 히어로 === */
.hero-label {{
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: {C_EMERALD_SOFT}; border: 1px solid rgba(181,243,109,0.25);
    color: {C_EMERALD}; padding: 0.35rem 0.9rem; border-radius: 999px;
    font-size: 0.8rem; font-weight: 600; letter-spacing: 0.05em;
    text-transform: uppercase; margin-bottom: 1.5rem;
}}
.hero-title {{
    font-size: 3.2rem; font-weight: 800; line-height: 1.1;
    letter-spacing: -0.03em; margin-bottom: 1.5rem;
}}
.hero-title .line {{ display: block; }}
.hero-title .highlight {{ color: {C_EMERALD}; }}
.hero-sub {{
    font-size: 1.1rem; color: {C_TEXT_SEC}; line-height: 1.7;
    margin-bottom: 2.5rem; max-width: 520px;
}}
.hero-cta {{ display: flex; gap: 1rem; }}
.btn-primary {{
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: linear-gradient(135deg, {C_EMERALD}, #A8E05A);
    color: #031A17; border: none; border-radius: 10px;
    padding: 0.9rem 2rem; font-size: 1rem; font-weight: 700;
    text-decoration: none; box-shadow: 0 4px 20px rgba(181,243,109,0.3);
    transition: transform 0.25s, box-shadow 0.25s;
}}
.btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 8px 30px rgba(181,243,109,0.45); }}
.btn-secondary {{
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: transparent; color: {C_TEXT};
    border: 1px solid rgba(120,210,160,0.2); border-radius: 10px;
    padding: 0.9rem 2rem; font-size: 1rem; font-weight: 600;
    text-decoration: none; transition: border-color 0.25s, color 0.25s;
}}
.btn-secondary:hover {{ border-color: {C_EMERALD}; color: {C_EMERALD}; }}
.hero-stats {{ display: flex; gap: 2rem; margin-top: 2.5rem; padding-top: 2rem; border-top: 1px solid rgba(120,210,160,0.2); }}
.hero-stat-num {{ font-size: 2rem; font-weight: 800; color: {C_EMERALD}; line-height: 1; }}
.hero-stat-label {{ font-size: 0.85rem; color: {C_TEXT_SEC}; margin-top: 0.25rem; }}
.viz-container {{
    background: {C_CARD}; border: 1px solid rgba(120,210,160,0.2);
    border-radius: 20px; padding: 1.5rem;
    box-shadow: 0 20px 60px rgba(0,0,0,0.4), inset 0 1px 0 rgba(120,210,160,0.1);
}}
/* === 섹션 === */
.section-title {{ font-size: 2.2rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 0.75rem; }}
.section-subtitle {{ font-size: 1.1rem; color: {C_TEXT_SEC}; line-height: 1.6; margin-bottom: 3rem; max-width: 600px; }}
.section-label {{
    display: inline-flex; align-items: center; gap: 0.4rem;
    font-size: 0.75rem; font-weight: 600; color: {C_EMERALD};
    text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 1rem;
}}
.section-label::before {{ content: ''; width: 20px; height: 2px; background: {C_EMERALD}; }}
/* === 문제 & 해결 === */
.ps-card {{
    background: {C_CARD}; border: 1px solid rgba(120,210,160,0.2);
    border-radius: 16px; padding: 2rem; position: relative; overflow: hidden;
}}
.ps-card::before {{
    content: ''; position: absolute; top: 0; left: 0; right: 0;
    height: 3px; background: linear-gradient(90deg, transparent, {C_EMERALD}, transparent);
    opacity: 0; transition: opacity 0.3s;
}}
.ps-card:hover::before {{ opacity: 1; }}
.ps-card.red {{ border-color: rgba(255,100,100,0.3); }}
.ps-card.red::before {{ background: linear-gradient(90deg, transparent, #FF6B6B, transparent); }}
.ps-card.green {{ border-color: rgba(181,243,109,0.3); }}
.ps-icon {{ width: 40px; height: 40px; border-radius: 10px; display: flex; align-items: center; justify-content: center; }}
.ps-card.red .ps-icon {{ background: rgba(255,100,100,0.15); color: #FF6B6B; }}
.ps-card.green .ps-icon {{ background: rgba(181,243,109,0.15); color: {C_EMERALD}; }}
.ps-label {{ font-size: 1rem; font-weight: 700; margin-bottom: 1.25rem; display: block; }}
.ps-body {{ font-size: 0.95rem; line-height: 1.7; color: {C_TEXT_SEC}; }}
.ps-body strong {{ color: {C_TEXT}; }}
.ps-note {{
    background: {C_CARD}; border: 1px solid rgba(120,210,160,0.2);
    border-radius: 12px; padding: 1.5rem; font-size: 0.9rem;
    color: {C_TEXT_SEC}; line-height: 1.6; margin-top: 1rem;
}}
.ps-note strong {{ color: {C_EMERALD}; }}
/* === 기능 카드 === */
.features-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.25rem; }}
.feature-card {{
    background: {C_CARD}; border: 1px solid rgba(120,210,160,0.2);
    border-radius: 16px; padding: 1.75rem; position: relative; overflow: hidden;
    transition: all 0.25s;
}}
.feature-card:hover {{
    border-color: rgba(181,243,109,0.4); transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(0,0,0,0.3);
}}
.feature-card::after {{
    content: ''; position: absolute; top: 0; left: 0; right: 0;
    height: 2px; background: linear-gradient(90deg, transparent, {C_EMERALD}, transparent);
    opacity: 0; transition: opacity 0.3s;
}}
.feature-card:hover::after {{ opacity: 1; }}
.feature-icon {{
    width: 56px; height: 56px; background: rgba(181,243,109,0.15);
    border: 1px solid rgba(181,243,109,0.2); border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 1.25rem;
}}
.feature-icon svg {{ width: 28px; height: 28px; }}
.feature-title {{ font-size: 1.1rem; font-weight: 700; margin-bottom: 0.6rem; }}
.feature-desc {{ font-size: 0.9rem; line-height: 1.6; color: {C_TEXT_SEC}; }}
.feature-desc strong {{ color: {C_TEXT}; }}
/* === 단계 흐름 === */
.steps-flow {{ display: flex; align-items: center; gap: 0; margin-bottom: 3rem; }}
.step-card {{
    flex: 1; height: 170px; overflow: hidden;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    background: {C_CARD} !important; border: 1px solid rgba(120,210,160,0.2) !important;
    border-radius: 14px !important; padding: 1.2rem 1rem !important; text-align: center !important; position: relative !important;
}}
.step-card:not(:last-child)::after {{
    content: '->'; position: absolute; right: -0.75rem; top: 50%;
    transform: translateY(-50%); font-size: 1.5rem; color: {C_EMERALD};
}}
.step-num {{
    width: 36px !important; height: 36px !important;
    background: linear-gradient(135deg, #B5F36D, #A8E05A) !important;
    color: #031A17 !important; border-radius: 50% !important;
    display: flex !important; align-items: center !important; justify-content: center !important;
    font-weight: 800 !important; font-size: 0.9rem !important; margin: 0 auto 0.8rem !important;
}}
.step-title {{ font-size: 0.95rem; font-weight: 700; margin-bottom: 0.4rem; }}
.step-desc {{ font-size: 0.8rem !important; color: {C_TEXT_SEC} !important; line-height: 1.5 !important; }}
/* === 기대 효과 === */
.value-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; }}
.value-card {{
    background: {C_CARD}; border: 1px solid rgba(120,210,160,0.2);
    border-radius: 12px; padding: 1.5rem; border-top: 2px solid {C_EMERALD};
}}
.value-icon {{ font-size: 1.8rem; margin-bottom: 0.75rem; }}
.value-title {{ font-size: 1rem; font-weight: 700; margin-bottom: 0.5rem; }}
.value-desc {{ font-size: 0.85rem; line-height: 1.6; color: {C_TEXT_SEC}; }}
/* === CTA === */
.cta-section {{
    background: linear-gradient(135deg, {C_PRIMARY}, #0A2620 50%, {C_BG});
    border-radius: 20px; padding: 4rem 3rem; text-align: center;
    position: relative; overflow: hidden; margin: 2rem 0;
}}
.cta-section::before {{
    content: ''; position: absolute; top: -80px; right: -100px;
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(181,243,109,0.2) 0%, transparent 70%);
}}
.cta-section::after {{
    content: ''; position: absolute; bottom: -60px; left: -80px;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(120,210,160,0.1) 0%, transparent 70%);
}}
.cta-title {{ font-size: 2.4rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 1rem; position: relative; z-index: 1; }}
.cta-sub {{ font-size: 1.1rem; color: {C_TEXT_SEC}; line-height: 1.6; margin-bottom: 2rem; position: relative; z-index: 1; }}
.cta-note {{ margin-top: 1.5rem; font-size: 0.8rem; color: {C_TEXT_SEC}; position: relative; z-index: 1; }}
/* === 푸터 === */
footer {{ background: {C_BG}; border-top: 1px solid rgba(120,210,160,0.2); padding: 3rem 2rem; margin-top: 3rem; }}
.footer-inner {{ max-width: 1100px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1.5rem; }}
.footer-brand {{ display: flex; align-items: center; gap: 0.75rem; }}
.footer-brand-name {{ font-size: 1.2rem; font-weight: 700; }}
.footer-brand-badge {{ font-size: 0.55rem; font-weight: 600; color: {C_EMERALD}; background: {C_EMERALD_SOFT}; border: 1px solid rgba(181,243,109,0.3); padding: 0.15rem 0.5rem; border-radius: 999px; letter-spacing: 0.1em; text-transform: uppercase; }}
.footer-links {{ display: flex; gap: 2rem; font-size: 0.9rem; }}
.footer-links a {{ color: {C_TEXT_SEC}; text-decoration: none; transition: color 0.2s; }}
.footer-links a:hover {{ color: {C_EMERALD}; }}
.footer-bottom {{ max-width: 1100px; margin: 1.5rem auto 0; padding-top: 1.5rem; border-top: 1px solid rgba(120,210,160,0.2); font-size: 0.8rem; color: {C_TEXT_SEC}; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem; }}
/* === 반응형 === */
@media (max-width: 900px) {{
    .hero-title {{ font-size: 2.2rem; }}
    .features-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .steps-flow {{ flex-direction: column; }}
    .step-card:not(:last-child)::after {{ display: none; }}
    .value-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .ps-comparison {{ grid-template-columns: 1fr; }}
    .section {{ padding: 3rem 1rem; }}
}}
@media (max-width: 600px) {{
    .features-grid {{ grid-template-columns: 1fr; }}
    .value-grid {{ grid-template-columns: 1fr; }}
    .cta-title {{ font-size: 1.8rem; }}
    .footer-inner {{ flex-direction: column; align-items: center; text-align: center; }}
    .footer-links {{ gap: 1.5rem; }}
}}
    <style>
    /* 대시보드 전환 버튼 스타일 (연두색) */
    .dashboard-start-btn {{
        display: inline-flex !important;
        align-items: center !important;
        gap: 0.5rem !important;
        background: linear-gradient(135deg, #B5F36D, #9FE855) !important;
        color: #031A17 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.85rem 1.8rem !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 20px rgba(181,243,109,0.35) !important;
        cursor: pointer !important;
        transition: transform 0.2s, box-shadow 0.2s !important;
    }}
    .dashboard-start-btn:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(181,243,109,0.5) !important;
    }}
    </style>
</style>
""",
        unsafe_allow_html=True,
    )


# ============================================================
# Header
# ============================================================
def render_header():
    st.markdown(
        f"""
        <div style="position:sticky;top:0;z-index:100;background:rgba(3,26,23,0.85);backdrop-filter:blur(12px);border-bottom:1px solid rgba(120,210,160,0.2)">
            <div style="max-width:1100px;margin:0 auto;padding:1rem 2rem;display:flex;align-items:center">
                <div style="display:flex;align-items:center;gap:0.75rem">
                    <svg width="32" height="32" viewBox="0 0 40 40" fill="none">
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
                    <span style="font-size:1.5rem;font-weight:800;letter-spacing:-0.03em;color:{C_TEXT}">{BRAND}</span>
                    <span style="font-size:0.6rem;font-weight:600;color:{C_EMERALD};background:{C_EMERALD_SOFT};border:1px solid rgba(181,243,109,0.3);padding:0.2rem 0.6rem;border-radius:999px;letter-spacing:0.1em;text-transform:uppercase">AI x DFT</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Hero
# ============================================================
def render_hero():
    # 대시보드 전환 버튼 (오른쪽 컬럼 위치에 배치)
    def _hero_start_dashboard():
        st.session_state.show_dashboard = True
        st.rerun()
    
    # CSS로 오른쪽 컬럼 위치에 배치
    st.markdown("""
    <style>
    /* 대시보드 전환 버튼 위치 */
    div[data-testid="stVerticalBlock"] > div:nth-child(1) {
        position: absolute !important;
        top: 52% !important;
        right: 5% !important;
        transform: translateY(-50%) !important;
        z-index: 100 !important;
    }
    /* 연두색 버튼 스타일 */
    div[data-testid="stButton"] button {
        background: linear-gradient(135deg, #B5F36D, #9FE855) !important;
        color: #031A17 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.85rem 1.8rem !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 20px rgba(181,243,109,0.35) !important;
        cursor: pointer !important;
    }
    div[data-testid="stButton"] button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(181,243,109,0.5) !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.button(
        "분석 대시보드 시작하기",
        on_click=_hero_start_dashboard,
        key="hero_start_btn",
        use_container_width=True,
        type="primary",
    )
    
    st.markdown(
        f"""
        <div style="min-height:85vh;display:flex;align-items:center;padding:3rem 0;position:relative;overflow:hidden">
            <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 20% 50%,rgba(181,243,109,0.06) 0%,transparent 50%),radial-gradient(ellipse at 80% 80%,rgba(12,80,60,0.1) 0%,transparent 40%);pointer-events:none"></div>
            <div style="max-width:1100px;margin:0 auto;padding:0 2rem;display:grid;grid-template-columns:1fr 1fr;gap:4rem;align-items:center;position:relative;z-index:1">
                <!-- 왼쪽 -->
                <div style="max-width:520px">
                    {svg_badge("AI x DFT 기반 소재 탐색 플랫폼", C_PRIMARY_MED)}
                    <h1 style="font-size:3.2rem;font-weight:800;line-height:1.1;letter-spacing:-0.03em;margin-bottom:1.5rem">
                        <span style="display:block">DFT 데이터로 예측하는</span>
                        <span style="display:block">더 넓은 소재의 <span style="color:{C_EMERALD}">가능성</span></span>
                    </h1>
                    <p style="font-size:1.1rem;color:{C_TEXT_SEC};line-height:1.7;max-width:520px;margin-bottom:2.5rem">
                        밀도범함수이론(DFT) 계산 결과를 <strong>가우시안 프로세스 회귀(GPR)</strong>로 학습하여,
                        아직 계산하지 않은 표면 조성의 흡착에너지를 예측하고
                        유망한 소재 후보를 사전에 선별하는 <strong>AI 기반 연구 보조 플랫폼</strong>입니다.
                    </p>
                    <div style="display:flex;gap:2rem;margin-top:0;padding-top:0;border-top:1px solid rgba(120,210,160,0.2)">
                        <div style="text-align:left"><div style="font-size:2rem;font-weight:800;color:{C_EMERALD};line-height:1">21</div><div style="font-size:0.85rem;color:{C_TEXT_SEC};margin-top:0.25rem">DFT 학습 포인트</div></div>
                        <div style="text-align:left"><div style="font-size:2rem;font-weight:800;color:{C_EMERALD};line-height:1">3</div><div style="font-size:0.85rem;color:{C_TEXT_SEC};margin-top:0.25rem">기체 동시 분석</div></div>
                        <div style="text-align:left"><div style="font-size:2rem;font-weight:800;color:{C_EMERALD};line-height:1">GPR</div><div style="font-size:0.85rem;color:{C_TEXT_SEC};margin-top:0.25rem">예측 모델</div></div>
                    </div>
                </div>
                <!-- 오른쪽 -->
                <div style="display:flex;flex-direction:column;align-items:flex-start;gap:1rem">
                    <div style="width:100%;max-width:320px;margin-bottom:1rem;height:46px" id="hero-start-btn-container"></div>
                    <a href="#problem-solution" style="display:inline-flex;align-items:center;gap:0.5rem;background:transparent;color:{C_TEXT};border:1px solid rgba(120,210,160,0.2);border-radius:10px;padding:0.9rem 2rem;font-size:1rem;font-weight:600;text-decoration:none;transition:border-color 0.25s,color 0.25s;width:100%;max-width:320px;text-align:center;justify-content:center">
                                            작동 방식 알아보기
                    </a>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
# ============================================================
# Problem & Solution
# ============================================================
def render_problem_solution():
    st.markdown(
        f"""
        <div style="padding:5rem 2rem" id="problem-solution">
            <div style="max-width:1100px;margin:0 auto">
                <div style="display:inline-flex;align-items:center;gap:0.4rem;font-size:0.75rem;font-weight:600;color:{C_EMERALD};text-transform:uppercase;letter-spacing:0.1em;margin-bottom:1rem">
                    Problem & Solution
                    <span style="width:20px;height:2px;background:{C_EMERALD};display:inline-block"></span>
                </div>
                <h2 style="font-size:2.2rem;font-weight:800;letter-spacing:-0.02em;margin-bottom:0.75rem">문제 &amp; 해결</h2>
                <p style="font-size:1.1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:3rem;max-width:600px">DFT 계산의 구조적 한계와, AI가 그 갭을 메우는 방식</p>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin-bottom:2rem">
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:16px;padding:2rem;position:relative;overflow:hidden">
                        <div style="position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,transparent,#FF6B6B,transparent);opacity:0;transition:opacity 0.3s"></div>
                        <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:1.25rem">
                            <div style="width:40px;height:40px;border-radius:10px;background:rgba(255,100,100,0.15);display:flex;align-items:center;justify-content:center">
                                {svg_cross()}
                            </div>
                            <div style="font-size:1rem;font-weight:700">기존 DFT 계산의 구조적 한계</div>
                        </div>
                        <div style="font-size:0.95rem;line-height:1.7;color:{C_TEXT_SEC}">
                            다양한 표면 조성에 대해 원자 구조 설정, 최적화, 에너지 계산을 <strong>반복</strong>해야 하므로,
                            탐색 범위가 넓어질수록 <strong>계산 시간과 비용이 크게 증가</strong>합니다.
                            표면 조성 조합이 많아질수록 경우의 수도 함께 늘어나,
                            모든 후보를 일일이 계산하기엔 현실적으로 부담이 큽니다.
                        </div>
                    </div>
                    <div style="background:{C_CARD};border:1px solid rgba(181,243,109,0.3);border-radius:16px;padding:2rem;position:relative;overflow:hidden">
                        <div style="position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,transparent,{C_EMERALD},transparent);opacity:0;transition:opacity 0.3s"></div>
                        <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:1.25rem">
                            <div style="width:40px;height:40px;border-radius:10px;background:rgba(181,243,109,0.15);display:flex;align-items:center;justify-content:center">
                                <svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#B5F36D" stroke-width="1.5">
                                    <path d="M22 12c0-5.523-4.477-10-10-10S2 6.477 2 12c0 4.991 3.662 9.127 8.447 9.884v-3.447h-2.292v-2.292h-2.292v-2.292H8.447c-2.122 0-3.847 1.725-3.847 3.847v3.447h-2.292V22h4.594v-2.292h2.292v-2.292h2.292v-2.292h4.594V12c0-2.122-1.725-3.847-3.847-3.847h-4.594z"/>
                                </svg>
                            </div>
                            <div style="font-size:1rem;font-weight:700">AI 기반 해결 접근</div>
                        </div>
                        <div style="font-size:0.95rem;line-height:1.7;color:{C_TEXT_SEC}">
                            일부 대표 조성에서 얻은 DFT 결과를 <strong>AI(GPR)가 학습</strong>하고,
                            아직 계산하지 않은 조성의 흡착에너지를 <strong>예측</strong>하여
                            유망한 표면 조성과 추가 DFT 계산이 필요한 후보를 <strong>우선 제안</strong>합니다.
                            모든 후보를 일일이 계산하지 않고도 탐색 방향을 효율적으로 결정할 수 있습니다.
                        </div>
                    </div>
                </div>
                <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:12px;padding:1.5rem;font-size:0.9rem;color:{C_TEXT_SEC};line-height:1.6;margin-top:1rem">
                    <strong style="color:{C_EMERALD}">핵심 철학:</strong> 이 플랫폼은 DFT를 <strong>대체</strong>하지 않습니다.
                    실험과 DFT는 상호 보완적 관계이며, 이 서비스는 DFT 계산의 부담을 줄이고
                    소재 탐색의 <strong>효율성을 높이는 AI 기반 연구 보조 도구</strong>입니다.
                    모든 예측과 추천은 <strong>참고용</strong>이며, 실제 소재 성능은 DFT 계산 및 실험으로 확인해야 합니다.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Features
# ============================================================
def render_features():
    st.markdown(
        f"""
        <div style="padding:5rem 2rem">
            <div style="max-width:1100px;margin:0 auto">
                <h2 id="features" style="font-size:2.2rem;font-weight:800;letter-spacing:-0.02em;margin-bottom:0.75rem">핵심 기능</h2>
                <p style="font-size:1.1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:3rem;max-width:600px">DFT 데이터 기반 AI 분석 플랫폼의 주요 기능</p>
                <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1.25rem">
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:16px;padding:1.75rem;position:relative;overflow:hidden;transition:all 0.25s">
                        <div style="position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,{C_EMERALD},transparent);opacity:0;transition:opacity 0.3s"></div>
                        <div style="width:56px;height:56px;background:rgba(181,243,109,0.15);border:1px solid rgba(181,243,109,0.2);border-radius:14px;display:flex;align-items:center;justify-content:center;margin-bottom:1.25rem">
                            {svg_database()}
                        </div>
                        <div style="font-size:1.1rem;font-weight:700;margin-bottom:0.6rem">흡착 에너지 예측</div>
                        <div style="font-size:0.9rem;line-height:1.6;color:{C_TEXT_SEC}">CO2, H2O, SO2 기체별 <strong>흡착 에너지</strong>를 조성에 따라 예측합니다. GPR 모델의 불확실성을 함께 표시하여 신뢰도 있는 해석을 지원합니다.</div>
                    </div>
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:16px;padding:1.75rem;position:relative;overflow:hidden;transition:all 0.25s">
                        <div style="position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,{C_EMERALD},transparent);opacity:0;transition:opacity 0.3s"></div>
                        <div style="width:56px;height:56px;background:rgba(181,243,109,0.15);border:1px solid rgba(181,243,109,0.2);border-radius:14px;display:flex;align-items:center;justify-content:center;margin-bottom:1.25rem">
                            {svg_compass()}
                        </div>
                        <div style="font-size:1.1rem;font-weight:700;margin-bottom:0.6rem">기체별 비교 분석</div>
                        <div style="font-size:0.9rem;line-height:1.6;color:{C_TEXT_SEC}">3가지 기체(CO2, H2O, SO2)의 흡착 특성을 <strong>동시에 비교</strong>합니다. 조성별로 각 기체의 흡착강도 차이를 확인하여 선택성 있는 소재 설계에 활용합니다.</div>
                    </div>
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:16px;padding:1.75rem;position:relative;overflow:hidden;transition:all 0.25s">
                        <div style="position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,{C_EMERALD},transparent);opacity:0;transition:opacity 0.3s"></div>
                        <div style="width:56px;height:56px;background:rgba(181,243,109,0.15);border:1px solid rgba(181,243,109,0.2);border-radius:14px;display:flex;align-items:center;justify-content:center;margin-bottom:1.25rem">
                            {svg_target()}
                        </div>
                        <div style="font-size:1.1rem;font-weight:700;margin-bottom:0.6rem">유망 소재 추천</div>
                        <div style="font-size:0.9rem;line-height:1.6;color:{C_TEXT_SEC}">GPR 예측 결과를 바탕으로 <strong>가장 유망한 표면 조성</strong>을 우선순위로 제안합니다. DFT 계산이 필요한 후보를 효율적으로 좁히는 데 도움을 줍니다.</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# How It Works
# ============================================================
def render_how_it_works():
    st.markdown(
        f"""
        <div style="padding:5rem 2rem" id="how-it-works">
            <div style="max-width:1100px;margin:0 auto">
                <div style="display:inline-flex;align-items:center;gap:0.4rem;font-size:0.75rem;font-weight:600;color:{C_EMERALD};text-transform:uppercase;letter-spacing:0.1em;margin-bottom:1rem">
                    How It Works
                    <span style="width:20px;height:2px;background:{C_EMERALD};display:inline-block"></span>
                </div>
                <h2 style="font-size:2.2rem;font-weight:800;letter-spacing:-0.02em;margin-bottom:0.75rem">작동 방식</h2>
                <p style="font-size:1.1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:3rem;max-width:600px">DFT 데이터에서 AI 예측을 거쳐 유망 소재 추천까지</p>
                <div style="display:flex;align-items:center;gap:0;margin-bottom:3rem">
                    <div class="step-card">
                                                                <div class="step-num">1</div>
                                                                <div class="step-title">DFT 계산 데이터</div>
                                                                <div class="step-desc">기존 DFT 계산 결과에서<br/>소재 조성 및 흡착에너지 데이터 확보</div>
                                                            </div>
                    <div class="step-card">
                                                                                    <div class="step-num">2</div>
                                                                                    <div class="step-title">GPR 모델 학습</div>
                                                                                    <div class="step-desc">Gaussian Process Regression으로<br/>데이터 학습 및 예측 모델 구축</div>
                                                                                </div>
                    <div class="step-card">
                                            <div class="step-num">3</div>
                        <div class="step-title">미계산 조성 예측</div>
                        <div class="step-desc">아직 계산하지 않은 표면 조성의<br/>흡착에너지 예측 및 분석</div>
                    </div>
                    <div class="step-card">
                                            <div class="step-num">4</div>
                        <div class="step-title">기체별 비교</div>
                        <div class="step-desc">CO2, H2O, SO2 기체별로<br/>흡착 특성을 비교 분석</div>
                    </div>
                    <div class="step-card">
                                            <div class="step-num">5</div>
                        <div class="step-title">유망 소재 추천</div>
                        <div class="step-desc">예측 결과 기반 유망 조성을<br/>우선순위별로 추천</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Expected Value (기대 효과)
# ============================================================
def render_expected_value():
    st.markdown(
        f"""
        <div style="padding:5rem 2rem">
            <div style="max-width:1100px;margin:0 auto">
                <div style="display:inline-flex;align-items:center;gap:0.4rem;font-size:0.75rem;font-weight:600;color:{C_EMERALD};text-transform:uppercase;letter-spacing:0.1em;margin-bottom:1rem">
                    Expected Value
                    <span style="width:20px;height:2px;background:{C_EMERALD};display:inline-block"></span>
                </div>
                <h2 style="font-size:2.2rem;font-weight:800;letter-spacing:-0.02em;margin-bottom:0.75rem">기대 효과</h2>
                <p style="font-size:1.1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:3rem;max-width:600px">이 플랫폼이 가져올 연구 환경의 변화</p>
                <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:1rem">
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:12px;padding:1.5rem;border-top:2px solid {C_EMERALD}">
                        <div style="font-size:1.8rem;margin-bottom:0.75rem">*</div>
                        <div style="font-size:1rem;font-weight:700;margin-bottom:0.5rem">연구 효율성 증대</div>
                        <div style="font-size:0.85rem;line-height:1.6;color:{C_TEXT_SEC}">DFT 계산 없이도 유망한 조성을 미리 탐색하여 <strong>불필요한 계산 부담을 줄이고</strong> 연구 속도를 높입니다.</div>
                    </div>
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:12px;padding:1.5rem;border-top:2px solid {C_EMERALD}">
                        <div style="font-size:1.8rem;margin-bottom:0.75rem">M</div>
                        <div style="font-size:1rem;font-weight:700;margin-bottom:0.5rem">탐색 범위 확장</div>
                        <div style="font-size:0.85rem;line-height:1.6;color:{C_TEXT_SEC}">한 번의 DFT 계산으로 <strong>수많은 가상 조성</strong>에 대한 예측 결과를 얻어, 더 넓은 소재 공간을 탐색할 수 있습니다.</div>
                    </div>
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:12px;padding:1.5rem;border-top:2px solid {C_EMERALD}">
                        <div style="font-size:1.8rem;margin-bottom:0.75rem">g</div>
                        <div style="font-size:1rem;font-weight:700;margin-bottom:0.5rem">탄소중립 기술 발전</div>
                        <div style="font-size:0.85rem;line-height:1.6;color:{C_TEXT_SEC}">CO2 포집 소재의 <strong>효율적인 탐색과 개발</strong>을 통해 탄소중립 목표 달성에 기여할 수 있는 기술적 기반을 제공합니다.</div>
                    </div>
                    <div style="background:{C_CARD};border:1px solid rgba(120,210,160,0.2);border-radius:12px;padding:1.5rem;border-top:2px solid {C_EMERALD}">
                        <div style="font-size:1.8rem;margin-bottom:0.75rem">h</div>
                        <div style="font-size:1rem;font-weight:700;margin-bottom:0.5rem">실험-DFT 상호보완</div>
                        <div style="font-size:0.85rem;line-height:1.6;color:{C_TEXT_SEC}">실험과 DFT를 <strong>대체하지 않고 상호보완</strong>하는 AI 도구로, 연구자의 판단을 돕는 보조 역할을 수행합니다.</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Final CTA
# ============================================================
def render_final_cta():
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,{C_PRIMARY},#0A2620 50%,{C_BG});border-radius:20px;padding:4rem 3rem;text-align:center;position:relative;overflow:hidden;margin:2rem 0">
            <div style="position:absolute;top:-80px;right:-100px;width:400px;height:400px;background:radial-gradient(circle,rgba(181,243,109,0.2) 0%,transparent 70%)"></div>
            <div style="position:absolute;bottom:-60px;left:-80px;width:300px;height:300px;background:radial-gradient(circle,rgba(120,210,160,0.1) 0%,transparent 70%)"></div>
            <h2 style="font-size:2.4rem;font-weight:800;letter-spacing:-0.02em;margin-bottom:1rem;position:relative;z-index:1">지금 분석을 시작하세요</h2>
            <p style="font-size:1.1rem;color:{C_TEXT_SEC};line-height:1.6;margin-bottom:2rem;position:relative;z-index:1">DFT 데이터로 예측하는 더 넓은 소재의 가능성을 직접 확인해보세요</p>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Footer
# ============================================================
def render_footer():
    st.markdown(
        f"""
        <footer style="background:{C_BG};border-top:1px solid rgba(120,210,160,0.2);padding:3rem 2rem;margin-top:3rem">
            <div style="max-width:1100px;margin:0 auto">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1.5rem">
                    <div style="display:flex;align-items:center;gap:0.75rem">
                        <svg width="32" height="32" viewBox="0 0 40 40" fill="none">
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
                        <span style="font-size:1.2rem;font-weight:700;color:{C_TEXT}">{BRAND}</span>
                        <span style="font-size:0.55rem;font-weight:600;color:{C_EMERALD};background:{C_EMERALD_SOFT};border:1px solid rgba(181,243,109,0.3);padding:0.15rem 0.5rem;border-radius:999px;letter-spacing:0.1em;text-transform:uppercase">AI x DFT</span>
                    </div>
                    <div style="display:flex;gap:2rem;font-size:0.9rem">
                        <a href="#" style="color:{C_TEXT_SEC};text-decoration:none;transition:color 0.2s">대시보드</a>
                        <a href="#problem-solution" style="color:{C_TEXT_SEC};text-decoration:none;transition:color 0.2s">작동 방식</a>
                    </div>
                </div>
                <div style="max-width:1100px;margin:1.5rem auto 0;padding-top:1.5rem;border-top:1px solid rgba(120,210,160,0.2);font-size:0.8rem;color:{C_TEXT_SEC};display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem">
                    <span>© 2026 {BRAND}. All rights reserved.</span>
                    <span>AI 예측은 참고용으로만 활용하세요.</span>
                </div>
            </div>
        </footer>
        """,
        unsafe_allow_html=True,
    )



# ============================================================
def main():
    st.set_page_config(
        page_title=f"{BRAND} - CO2 포집 소재 탐색 플랫폼",
        page_icon="E",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_css()
    render_header()
    render_hero()
    render_problem_solution()
    render_features()
    render_how_it_works()
    render_expected_value()
    render_final_cta()
    render_footer()


if __name__ == "__main__":
    main()
