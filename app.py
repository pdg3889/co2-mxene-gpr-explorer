# ============================================================
# app.py
# CO₂ 포집 소재 탐색 웹 서비스 (Streamlit)
# ============================================================
# 구성:
#   - 사이드바: 프로젝트 안내 + 기능 메뉴 + 전역 설정
#   - 메인: 선택한 기능의 입력/실행/결과/다운로드
#
# 연결:
#   - model.py의 GPRManager, 검증, 추천 함수들을 호출
#   - @st.cache_resource로 GPRManager 인스턴스 유지
#   - 세션 내 데이터 수정 가능 (앱 재시작 시 파일 기준으로 초기화)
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


# ============================================================
# 0. 페이지 설정 & 캐시
# ============================================================

st.set_page_config(
    page_title="CO₂ MXene 탐색기",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_gpr_manager():
    """
    GPRManager 인스턴스를 캐시하여 앱 재실행 시에도 유지.
    데이터 편집/재학습은 이 인스턴스 위에서 수행.
    앱 재시작(새로고침/재접속) 시 파일 기준으로 다시 로드됨 → 세션only 정책과 일치.
    """
    mgr = model.GPRManager()
    mgr.load_all()
    return mgr


# 최초 1회: 데이터 템플릿 보장
model.initialize_data_files()

# GPRManager 로드
gpr = get_gpr_manager()

# ============================================================
# 1. 전역 상태 & 헬퍼
# ============================================================

# 세션 분석 결과 저장 (종합 보고서용)
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = []

# 현재 세션에서 데이터 편집이 있었는지 추적 (재학습 트리거용)
if "data_dirty" not in st.session_state:
    st.session_state.data_dirty = False


def reset_gpr_cache():
    """GPRManager 캐시를 초기화하고 다시 로드+학습."""
    get_gpr_manager.clear()
    # 파이썬 가비지 컬렉션 + 다음 get_gpr_manager() 호출에서 새로 생성
    # 단, st.cache_resource는 키 기반으로 동작하므로 clear() 후 재호출 필요
    global gpr
    gpr = get_gpr_manager()
    # 데이터 편집 후 재학습은 각 기능에서 명시적으로 처리


def get_composition_options():
    """조성 선택용 리스트: (id, name) 튜플."""
    return [(c["id"], c["name"]) for c in gpr.compositions]


def get_gases():
    """기체 선택지."""
    return model.VALID_GASES


def fmt_energy(val):
    """흡착에너지 표시 포맷."""
    if val is None:
        return "—"
    return f"{val:.4f} eV"


def fmt_std(val):
    """표준편차 표시 포맷."""
    if val is None:
        return "—"
    return f"{val:.4f} eV"


def add_to_session_history(title, result_type, data):
    """
    세션 분석 기록 저장.
    - title: 분석 제목 (예: "C5 CO₂ 흡착에너지 예측")
    - result_type: 결과 유형 태그
    - data: 결과 dict 또는 DataFrame 등
    """
    st.session_state.analysis_results.append({
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": title,
        "type": result_type,
        "data": data,
    })


# ============================================================
# 2. 사이드바
# ============================================================

st.sidebar.title("🌍 CO₂ MXene 탐색기")
st.sidebar.markdown("""
**DFT 계산 결과 기반 AI(GPR) 소재 탐색 웹 서비스**

MXene 표면의 O·F·OH 조성비에 따른 CO₂, H₂O, SO₂ 흡착에너지를
Gaussian Process Regression으로 예측하고, 유망 조성과 추가 계산 후보를 추천합니다.

> ⚠️ 이 서비스는 **DFT 계산을 대체하지 않습니다.**  
> 예측 결과는 참고용이며, 실제 흡착 특성은 DFT 계산 및 실험으로 확인해야 합니다.
""")

# ---- 기능 메뉴 ----
st.sidebar.subheader("🔍 분석 기능")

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

choice = st.sidebar.radio("원하는 기능을 선택하세요", list(menu_options.keys()))
menu_key = menu_options[choice]

# ---- 전역 설정 (가중치/임계값) ----
st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ 설정")

w_sel = st.sidebar.slider(
    "선택성 가중치 (w_sel)",
    min_value=0.0, max_value=5.0, value=model.DEFAULT_W_SEL, step=0.1,
    help="클수록 CO₂ vs 경쟁 기체 상대 지표가 순위를 더 좌우합니다.",
)
w_unc = st.sidebar.slider(
    "불확실성 페널티 (w_unc)",
    min_value=0.0, max_value=5.0, value=model.DEFAULT_W_UNC, step=0.1,
    help="클수록 예측 Uncertainty가 높은 조성이 더 많이 걸러집니다.",
)
k_ucb = st.sidebar.slider(
    "UCB 불확실성 계수 (k)",
    min_value=0.0, max_value=5.0, value=model.DEFAULT_K_UCB, step=0.1,
    help="클수록 불확실성을 더 중시하여 탐색 중심 추천이 됩니다.",
)
threshold_std = st.sidebar.number_input(
    "Uncertainty 임계값 (eV)",
    min_value=0.0, max_value=1.0, value=model.UNCERTAINTY_LOW_MAX, step=0.01,
    help="'불확실성 높음' 기준. 실제 데이터로 학습 후 조정하세요.",
)

# ---- 데이터 현황 ----
st.sidebar.markdown("---")
st.sidebar.subheader("📈 데이터 현황")

summary = model.get_data_summary(gpr)
c1, c2, c3 = st.sidebar.columns(3)
c1.metric("정의된 조성", summary["compositions_count"])
c2.metric("총 데이터 행", summary["total_rows"])
c3.metric("수치 입력 행", summary["filled_rows"])

st.sidebar.markdown("기체별 학습 데이터:")
for gas in model.VALID_GASES:
    info = summary["per_gas"][gas]
    has_model = "✅" if info["model_exists"] else "❌"
    st.sidebar.text(f"  {gas}: {info['count']}개 {has_model}")

# LOO-CV 결과 요약 (검증 기반)
st.sidebar.markdown("---")
st.sidebar.subheader("🔬 LOO-CV 예측 정밀도 (참고)")
st.sidebar.markdown(
    "Leave-One-Out 교차검증 결과 (n=7, 제한적):\n"
    "- CO₂: MAE ≈ 0.12 eV, RMSE ≈ 0.18 eV\n"
    "- H₂O: MAE ≈ 0.25 eV, RMSE ≈ 0.34 eV\n"
    "- SO₂: MAE ≈ 0.41 eV, RMSE ≈ 0.54 eV\n"
    "※ 재대입 오차(≈0.0001 eV)와 실제 예측 정밀도는 크게 다름."
)
st.sidebar.markdown(
    "⚠️ 유의사항:\n"
    "- 표본 n=7로 통계적 신뢰도 제한적\n"
    "- 학습 데이터와 먼 조성(외삽) 성능은 불확실\n"
    "- 특히 C5(O:F=50:50) 주변에서 LOO-CV 오차 큼"
)

# ============================================================
# 4. 각 화면 구현 (함수 정의)
# ============================================================

def render_home():
    """개요 화면."""
    st.title("🌍 CO₂ MXene 탐색기")

    st.markdown("""
    **MXene 표면 조성(O·F·OH)에 따른 CO₂ 포집 흡착 특성을 탐색하는 웹 서비스입니다.**

    DFT 계산 결과를 Gaussian Process Regression(GPR)으로 학습하여,
    아직 계산되지 않은 조성의 흡착에너지를 예측하고 유망 후보를 추천합니다.

    ### 주요 기능

    | 기능 | 설명 |
    |------|------|
    | 📊 데이터 관리 | DFT 흡착에너지 데이터 조회 및 편집 |
    | 🔮 흡착에너지 예측 | 특정 조성·기체의 흡착에너지와 Uncertainty 예측 |
    | ⚖️ 3기체 비교 | 한 조성에서 CO₂·H₂O·SO₂ 흡착 특성 비교 |
    | ⭐ 유망 조성 추천 | CO₂ 흡착 강도 + 경쟁 기체 대비 상대 지표로 유망 조성 추천 |
    | 🔬 DFT 후보 추천 | 예측Uncertainty가 큰 조성을 탐색 중심으로 추천 (2가지 방식) |
    | 📥 다운로드 | 분석 결과를 CSV 및 종합 보고서로 다운로드 |

    ### 사용 방법

    1. 좌측 사이드바에서 원하는 기능을 선택하세요.
    2. 조성을 선택하거나 직접 입력하세요.
    3. 실행 버튼을 눌러 결과를 확인하세요.
    4. 결과를 CSV 또는 보고서로 다운로드할 수 있습니다.

    ### 주의 사항

    - 현재 모델은 **7개 대표 조성** 데이터로 학습됩니다 (기체별 7개).
    - 학습 데이터와 조성 공간이 먼 지점일수록 예측 Uncertainty가 커집니다.
    - 예측 결과는 **DFT 계산을 대체하지 않으며**, 참고 자료로 활용해야 합니다.
    - 선택성 관련 지표는 실제 선택도가 아니라 **예측 흡착에너지 차이 기반 상대 지표**입니다.
    - **C5(O:F=50:50)**는 세 기체 흡착에너지가 모두 양수(절대 흡착 약함)이면서,
      유일하게 CO₂가 H₂O·SO₂보다 상대적으로 유리한(덜 양수) 학습 데이터입니다.
    - Leave-One-Out 교차검증 결과, C5 주변에서 예측 오차가 크게 나타날 수 있어
      F-rich 조성 추천은 특히 참고용입니다.
    """)

    # 빠른 시작: 데이터가 있으면 샘플 예측 미리보기
    summary = model.get_data_summary(gpr)
    if summary["filled_rows"] > 0:
        st.subheader("📌 빠른 미리보기")
        st.info("학습 데이터가 있습니다. 아래 기능 중 하나를 선택해 탐색을 시작하세요.")
        st.markdown("""
        **시작 추천:**
        1. [흡착에너지 예측](#predict)에서 C1(O 100%)의 CO₂ 흡착에너지를 확인해보세요.
        2. [3기체 비교](#compare)에서 C1 조성의 세 기체 흡착을 비교해보세요.
        3. [유망 조성 추천](#recommend_promise)에서 가중치를 조절하며 탐색해보세요.
        """)
    else:
        st.subheader("📌 시작하기")
        st.warning("아직 DFT 흡착에너지 데이터가 입력되지 않았습니다.")
        st.info("왼쪽 **[데이터 관리]** 메뉴에서 데이터를 입력하거나, 템플릿을 확인하세요.")
        st.markdown("""
        **데이터 입력 순서:**
        1. [데이터 관리] 화면에서 adsorption_energy_eV 열에 DFT 계산값을 입력하세요.
        2. [모델 상태] 화면에서 재학습을 진행하세요.
        3. 이후 예측·비교·추천 기능을 사용할 수 있습니다.
        """)


def render_data_management():
    """데이터 관리 화면: 조성 조회 + 흡착 데이터 조회/편집."""
    st.title("📊 데이터 관리")
    st.markdown("DFT 계산에 얻은 흡착에너지 데이터를 조회하고 편집할 수 있습니다.")

    # 탭: 조성 정의 / 흡착 데이터 / 검증
    tab1, tab2, tab3 = st.tabs(["📋 조성 정의", "📈 흡착에너지 데이터", "✅ 데이터 검증"])

    # ---- 탭 1: 조성 정의 ----
    with tab1:
        st.subheader("대표 표면 조성 정의 (7종)")

        comp_df = pd.DataFrame(gpr.compositions)
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        st.markdown("""
        **조성 표현:**
        - O, F, OH의 표면 분율 (합 = 1)
        - 이 분율들이 GPR 모델의 입력 피처(X)로 사용됩니다.
        """)

        # 조성 직접 추가 UI
        st.subheader("➕ 새로운 조성 추가 (선택)")
        with st.expander("새 조성 정의하기"):
            new_id = st.text_input("조성 ID (예: C8)", value="C8")
            new_name = st.text_input("조성 이름 (예: O:F:OH=2:1:1)", value="")
            col_o, col_f, col_oh = st.columns(3)
            with col_o:
                new_o = st.number_input("O 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
            with col_f:
                new_f = st.number_input("F 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
            with col_oh:
                new_oh = st.number_input("OH 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
            new_desc = st.text_input("설명 (선택)", value="")

            if st.button("조성 추가"):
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
                    # ID 중복 확인
                    existing_ids = [c["id"] for c in gpr.compositions]
                    if new_comp["id"] in existing_ids:
                        st.error(f"이미 존재하는 조성 ID입니다: {new_comp['id']}")
                    else:
                        gpr.compositions.append(new_comp)
                        # compositions.json에도 저장 (세션 지속성 보조)
                        with open(model.COMPOSITIONS_FILE, "w", encoding="utf-8") as f:
                            json.dump({"compositions": gpr.compositions}, f, indent=2, ensure_ascii=False)
                        st.success(f"조성 '{new_comp['id']}' ({new_comp['name']}) 추가 완료!")
                        st.rerun()

    # ---- 탭 2: 흡착 데이터 ----
    with tab2:
        st.subheader("흡착에너지 데이터 (DFT 계산값)")

        if len(gpr.df) == 0:
            st.warning("아직 데이터가 없습니다. 템플릿을 확인하거나 데이터를 입력해주세요.")
        else:
            # 데이터 표시 (편집 가능하게)
            df_display = gpr.df.copy()
            # 빈 값을 띄어쓰기 없이 표시
            df_display["adsorption_energy_eV"] = df_display["adsorption_energy_eV"].fillna("")

            st.dataframe(df_display, use_container_width=True, hide_index=True)

            st.markdown("""
            **데이터 형식:**
            - `composition_id`: 조성 ID (C1~C7 등)
            - `gas`: 기체 종류 (CO2, H2O, SO2)
            - `adsorption_energy_eV`: 흡착에너지 (eV 단위, 음수 = 강한 흡착)
            - `notes`: 메모/출처 (선택)
            """)

            # 데이터 편집: 행 추가
            st.subheader("➕ 데이터 행 추가")
            with st.expander("새 데이터 행 추가하기"):
                add_col1, add_col2, add_col3, add_col4 = st.columns(4)
                with add_col1:
                    add_cid = st.selectbox(
                        "조성 ID", options=[c["id"] for c in gpr.compositions],
                        key="add_cid"
                    )
                with add_col2:
                    add_gas = st.selectbox(
                        "기체", options=model.VALID_GASES,
                        key="add_gas"
                    )
                with add_col3:
                    add_energy = st.text_input(
                        "흡착에너지 (eV)", value="", key="add_energy",
                        help="숫자로 입력. 예: -0.85"
                    )
                with add_col4:
                    add_notes = st.text_input("notes (선택)", value="", key="add_notes")

                if st.button("데이터 행 추가"):
                    # 조성 존재 확인
                    comp = gpr.get_composition_by_id(add_cid)
                    if comp is None:
                        st.error(f"존재하지 않는 조성 ID: {add_cid}")
                    else:
                        # 숫자 변환 시도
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

            # 데이터 편집: 값 수정 (간단히 특정 셀 수정)
            st.subheader("✏️ 데이터 값 수정")
            with st.expander("특정 행의 흡착에너지 수정"):
                edit_cid = st.selectbox("조성 ID", options=[c["id"] for c in gpr.compositions], key="edit_cid")
                edit_gas = st.selectbox("기체", options=model.VALID_GASES, key="edit_gas")

                # 해당 행 찾기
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
                if st.button("수정"):
                    if edit_energy.strip() == "":
                        new_val = ""
                    else:
                        try:
                            new_val = float(edit_energy)
                        except ValueError:
                            st.error("올바른 숫자를 입력해주세요.")
                            st.stop()

                    # df 업데이트
                    idx = gpr.df.index[mask]
                    if len(idx) > 0:
                        gpr.df.loc[idx[0], "adsorption_energy_eV"] = new_val
                        st.success(f"{edit_cid} + {edit_gas} 데이터 수정 완료.")
                        st.rerun()

            # 데이터 초기화 버튼 (주의)
            st.subheader("⚠️ 데이터 초기화")
            st.warning("이 버튼을 누르면 adsorption.csv가 템플릿(빈 흡착에너지)으로 초기화됩니다.")
            if st.button("데이터 초기화 (주의!)", type="destructive"):
                model.initialize_data_files()
                # GPRManager의 df도 다시 로드
                gpr.df = model.load_adsorption_data()
                st.success("데이터가 템플릿으로 초기화되었습니다.")
                st.rerun()

    # ---- 탭 3: 데이터 검증 ----
    with tab3:
        st.subheader("데이터 검증 결과")

        issues = []

        # 1. 조성 검증
        st.markdown("**조성 검증**")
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

        # 2. 흡착 데이터 검증
        st.markdown("**흡착 데이터 검증**")
        if len(gpr.df) > 0:
            for idx, row in gpr.df.iterrows():
                ok, msg = model.validate_adsorption_row(row, gpr.compositions)
                if not ok:
                    st.error(f"⚠️ 행 {idx}: {msg}")
                    issues.append(msg)
            st.success(f"✅ {len(gpr.df)}행 중 검증 통과.")
        else:
            st.info("검증할 데이터가 없습니다.")

        # 3. 중복 확인
        st.markdown("**중복 확인**")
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
    """모델 상태 화면: 학습 현황, 재학습."""
    st.title("🧠 모델 상태")

    st.markdown("""
    **Gaussian Process Regression(GPR) 모델 현황입니다.**

    기체별로 흡착에너지 데이터를 학습하여, 새로운 조성의 흡착에너지를 예측할 수 있게 합니다.
    """)

    summary = model.get_data_summary(gpr)

    # 기체별 학습 상태
    st.subheader("기체별 학습 상태")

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

        # 학습 데이터 목록
        if info["count"] > 0:
            st.markdown("**학습에 사용된 조성:**")
            X, y = gpr.get_Xy_for_gas(gas)
            comp_map = {c["id"]: c for c in gpr.compositions}
            for i in range(len(X)):
                # 해당 조성이 무엇인지 찾기 (거꾸로 매핑)
                found_id = None
                for cid, c in comp_map.items():
                    if abs(c["O"] - X[i][0]) < 0.001 and abs(c["F"] - X[i][1]) < 0.001 and abs(c["OH"] - X[i][2]) < 0.001:
                        found_id = cid
                        break
                if found_id:
                    st.text(f"  {found_id} ({comp_map[cid]['name']}): {y[i]:.4f} eV")
                else:
                    st.text(f"  O={X[i][0]:.3f}, F={X[i][1]:.3f}, OH={X[i][2]:.3f}: {y[i]:.4f} eV")

        st.markdown("---")

    # C5 특별 주의사항
    st.subheader("⚠️ C5(O:F=50:50) 특별 주의사항")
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

    # 재학습 버튼
    st.subheader("🔄 재학습")
    st.markdown("""
    데이터를 추가/수정한 후 모델 예측을 갱신하려면 재학습을 실행하세요.

    **재학습은 현재 메모리에 로드된 데이터로 수행됩니다.**
    """)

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
        st.markdown("""
        **재학습 후:**
        - 변경된 데이터로 GPR 모델이 다시 학습됩니다.
        - 이후 예측·추천 결과가 새 모델 기준으로 갱신됩니다.
        - 앱 재시작 시 files에서 다시 로드되므로, 데이터 수정이 files에도 반영되었는지 확인하세요.
        """)

    # 전체 데이터 요약
    st.subheader("📊 데이터 요약")
    summary = model.get_data_summary(gpr)
    st.write(f"- **총 데이터 행:** {summary['total_rows']}")
    st.write(f"- **수치 입력 행:** {summary['filled_rows']}")
    st.write(f"- **정의된 조성 수:** {summary['compositions_count']}")
    st.write("- **기체 목록:** " + ", ".join(model.VALID_GASES))


def render_prediction():
    """흡착에너지 예측 화면."""
    st.title("🔮 흡착에너지 예측")
    st.markdown("""
    특정 표면 조성에서 특정 기체의 흡착에너지와 예측 Uncertainty를 확인합니다.
    """)

    # ---- 입력: 조성 ----
    st.subheader("1. 표면 조성 선택")

    col_sel, col_direct = st.columns([1, 1])

    with col_sel:
        st.markdown("**기존 조성 선택**")
        comp_options = get_composition_options()
        selected_comp_id = st.selectbox(
            "조성 선택", options=[c[0] for c in comp_options],
            format_func=lambda x: f"{x} — {dict(comp_options)[x]}",
            key="pred_comp_sel"
        )
        selected_comp = gpr.get_composition_by_id(selected_comp_id)
        if selected_comp:
            st.text(f"선택 조성: {selected_comp['name']}")
            st.text(f"O={selected_comp['O']:.3f}, F={selected_comp['F']:.3f}, OH={selected_comp['OH']:.3f}")

    with col_direct:
        st.markdown("**직접 입력**")
        d_o = st.number_input("O 분율", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="pred_do")
        d_f = st.number_input("F 분율", min_value=0.0, max_value=1.0, value=0.5, step=0.01, key="pred_df")
        d_oh = st.number_input("OH 분율", min_value=0.0, max_value=1.0, value=0.0, step=0.01, key="pred_doh")

        direct_comp = {"O": d_o, "F": d_f, "OH": d_oh}
        ok, msg = model.validate_composition(direct_comp)
        if not ok:
            st.error(f"⚠️ 조성 검증 오류: {msg}")
        else:
            st.success("✅ 조성 분율 합 = 1 (검증 통과)")

    # 사용할 조성 결정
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

    # ---- 입력: 기체 ----
    st.subheader("2. 기체 선택")
    gas = st.selectbox("예측할 기체", options=model.VALID_GASES, key="pred_gas")

    # ---- 실행 ----
    st.subheader("3. 예측 실행")
    if st.button("🔮 흡착에너지 예측", type="primary", key="pred_run"):
        # 학습 데이터 확인
        per_gas = model.get_data_summary(gpr)["per_gas"]
        if not per_gas[gas]["model_exists"]:
            st.error(f"{gas} 모델이 없습니다. 흡착 데이터를 입력하고 재학습해주세요. (현재 {per_gas[gas]['count']}개)")
            st.stop()

        # 예측
        result = gpr.predict(gas, comp_for_pred)

        if not result["model_exists"]:
            st.error(result["message"])
            st.stop()

        # 결과 저장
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

        # --- 결과 표시 ---
        st.markdown("---")
        st.subheader("📊 예측 결과")

        # 수치 카드
        m_col, s_col, u_col = st.columns(3)
        with m_col:
            st.metric("예측 흡착에너지", fmt_energy(result["mean"]))
        with s_col:
            st.metric("예측 표준편차 (Uncertainty)", fmt_std(result["std"]))
        with u_col:
            st.metric("Uncertainty 수준", result["uncertainty_level"])

        # 그래프 (Plotly: 오차막대)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=[gas],
            y=[result["mean"]],
            error_y=dict(type="data", array=[result["std"]], visible=True),
            marker_color="royalblue",
            name="예측값",
        ))
        fig.update_layout(
            title=f"{comp_label} — {gas} 흡착에너지 예측",
            yaxis_title="흡착에너지 (eV)",
            height=400,
            showlegend=False,
        )
        fig.update_yaxes(title_text="흡착에너지 (eV)")
        st.plotly_chart(fig, use_container_width=True)

        # 주의사항
        st.markdown("---")
        st.subheader("⚠️ 예측 참고사항")
        st.info(result["caveat"])

        # C5 또는 F-rich 조성에 대한 특별 경고
        comp_o = comp_for_pred["O"]
        comp_f = comp_for_pred["F"]
        is_f_rich_like_c5 = comp_f >= 0.4 and comp_o <= 0.6 and comp_oh <= 0.2 if (comp_oh := comp_for_pred["OH"]) else False
        if is_f_rich_like_c5:
            st.warning(
                "⚠️ F-rich 조성(O:F 비율이 높은 영역)에 대한 예측입니다.\n"
                "Leave-One-Out 교차검증 결과, C5(O:F=50:50)와 유사한 이 영역에서는\n"
                "예측 오차가 크게 나타날 수 있습니다 (CO₂ LOO 오차는 최대 0.40 eV).\n"
                "이 예측은 특히 참고용이며, 실제 DFT 계산으로 확인이 필요합니다."
            )

        # 다운로드
        st.subheader("📥 결과 다운로드")
        download_prediction_csv(result_record)

        # 세션 기록 반영 안내
        st.success("분석 결과가 세션 기록에 저장되었습니다. [다운로드] 메뉴에서 종합 보고서를 받을 수 있습니다.")


def render_comparison():
    """3기체 비교 화면."""
    st.title("⚖️ 3기체 비교 (CO₂ · H₂O · SO₂)")
    st.markdown("""
    특정 표면 조성에서 세 기체(CO₂, H₂O, SO₂)의 흡착에너지 예측값을 비교합니다.
    """)

    # ---- 입력: 조성 ----
    st.subheader("1. 표면 조성 선택")

    col_sel, col_direct = st.columns([1, 1])

    with col_sel:
        st.markdown("**기존 조성 선택**")
        comp_options = get_composition_options()
        selected_comp_id = st.selectbox(
            "조성 선택", options=[c[0] for c in comp_options],
            format_func=lambda x: f"{x} — {dict(comp_options)[x]}",
            key="cmp_comp_sel"
        )
        selected_comp = gpr.get_composition_by_id(selected_comp_id)

    with col_direct:
        st.markdown("**직접 입력**")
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

    # ---- 실행 ----
    st.subheader("2. 비교 실행")
    if st.button("⚖️ 3기체 비교 실행", type="primary", key="cmp_run"):
        # 모델 확인
        summary = model.get_data_summary(gpr)
        missing = [g for g in model.VALID_GASES if not summary["per_gas"][g]["model_exists"]]
        if missing:
            st.error(f"다음 기체 모델이 없습니다: {', '.join(missing)}. 데이터를 입력하고 재학습해주세요.")
            st.stop()

        # 비교 결과
        result = model.compare_gases(gpr, comp_for_pred)

        # 결과 저장
        result_record = {
            "composition": comp_for_pred,
            "composition_label": comp_label,
            "predictions": result["predictions"],
            "co2_vs_h2o": result["co2_vs_h2o"],
            "co2_vs_so2": result["co2_vs_so2"],
        }
        add_to_session_history(f"{comp_label} — 3기체 비교", "comparison", result_record)

        # --- 결과 표시 ---
        st.markdown("---")
        st.subheader("📊 3기체 예측 비교")

        # 표로 표시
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

        # 그래프: 막대 + 오차막대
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
                colors.append("royalblue")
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
        fig.update_layout(
            title=f"{comp_label} — 3기체 흡착에너지 비교",
            yaxis_title="흡착에너지 (eV)",
            height=450,
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

        # 상대 지표 설명
        st.markdown("---")
        st.subheader("📐 상대 지표 (실제 선택도 아님)")
        if result["co2_vs_h2o"] is not None:
            co2h2o = result["co2_vs_h2o"]
            st.markdown(f"""
            **CO₂ vs H₂O:** {co2h2o:.4f} eV  
            (음수 = CO₂ 예측 흡착이 H₂O보다 강함, 양수 = H₂O가 더 강함)  
            ⚠️ 이는 **실제 선택도가 아니라** 두 기체의 예측 흡착에너지 차이 기반 상대 지표입니다.
            """)
        if result["co2_vs_so2"] is not None:
            co2so2 = result["co2_vs_so2"]
            st.markdown(f"""
            **CO₂ vs SO₂:** {co2so2:.4f} eV  
            (음수 = CO₂ 예측 흡착이 SO₂보다 강함, 양수 = SO₂가 더 강함)  
            ⚠️ 이는 **실제 선택도가 아니라** 두 기체의 예측 흡착에너지 차이 기반 상대 지표입니다.
            """)

        # Uncertainty 요약
        st.markdown("---")
        st.subheader("⚠️ Uncertainty 참고사항")
        for gas in model.VALID_GASES:
            p = result["predictions"][gas]
            if p["model_exists"]:
                st.info(model.make_prediction_caveat(p["std"], composition_id=None))

        # 다운로드
        st.subheader("📥 결과 다운로드")
        download_comparison_csv(result_record)

        st.success("분석 결과가 세션 기록에 저장되었습니다.")


def render_recommend_promise():
    """기능 1: 유망 조성 추천."""
    st.title("⭐ 유망 조성 추천")
    st.markdown("""
    CO₂ 흡착 강도와 H₂O·SO₂ 대비 상대 지표, 예측 Uncertainty를 함께 고려하여
    CO₂ 포집에 유망할 가능성이 있는 표면 조성을 추천합니다.
    """)

    # 가중치 표시
    st.subheader("⚙️ 추천 기준 설정 (사이드바에서 조절 가능)")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("선택성 가중치 (w_sel)", w_sel)
    with c2:
        st.metric("Uncertainty 페널티 (w_unc)", w_unc)
    with c3:
        st.metric("추천 개수 (top_n)", 5)

    st.markdown("""
    **점수 계산식:**  
    `score = −mean_CO₂ + w_sel × max(0, mean_H₂O − mean_CO₂) + w_sel × max(0, mean_SO₂ − mean_CO₂) − w_unc × std_CO₂`

    - **−mean_CO₂**: CO₂ 흡착 강도 (더 강한 흡착 = 더 큰 점수)
    - **선택성 항**: CO₂가 H₂O·SO₂보다 강하게 흡착될 예측일 때 보너스 (실제 선택도 아님)
    - **−w_unc × std_CO₂**: Uncertainty 페널티
    """)

    # 실행
    st.subheader("📊 유망 조성 추천 실행")
    top_n = st.number_input("추천 개수", min_value=1, max_value=20, value=5, step=1, key="promise_topn")

    if st.button("⭐ 유망 조성 추천", type="primary", key="promise_run"):
        summary = model.get_data_summary(gpr)
        if not summary["per_gas"]["CO2"]["model_exists"]:
            st.error("CO₂ 모델이 없습니다. 흡착 데이터를 입력하고 재학습해주세요.")
            st.stop()

        results = model.recommend_promising_compositions(
            gpr, top_n=top_n, w_sel=w_sel, w_unc=w_unc
        )

        if not results:
            st.warning("추천 결과를 생성할 수 없습니다.")
            st.stop()

        # 결과 저장
        result_record = {
            "type": "promise_recommendation",
            "composition_label": "조성 공간 탐색",
            "w_sel": w_sel,
            "w_unc": w_unc,
            "top_n": top_n,
            "results": results,
        }
        add_to_session_history(f"유망 조성 추천 (w_sel={w_sel}, w_unc={w_unc}, top_n={top_n})", "promise", result_record)

        # --- 결과 표시 ---
        st.markdown("---")
        st.subheader("📊 추천 결과")

        # 경고 문구
        st.info(model.make_recommendation_caveat(is_promising=True))

        # C5 관련 특별 경고 (LOO-CV 결과 기반)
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

        # 표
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

        # 그래프: 상위 조성의 CO₂ 예측값 막대 (오차막대)
        fig = go.Figure()
        rankings = [r["rank"] for r in results]
        means = [r["mean_CO2"] for r in results]
        stds = [r["std_CO2"] for r in results]
        labels = [f"#{r['rank']}\nO={r['composition']['O']:.2f}\nF={r['composition']['F']:.2f}" for r in results]

        fig.add_trace(go.Bar(
            x=labels,
            y=means,
            error_y=dict(type="data", array=stds, visible=True),
            marker_color="royalblue",
            name="CO₂ 예측 흡착에너지",
        ))
        fig.update_layout(
            title=f"상위 {top_n}개 유망 조성 — CO₂ 예측 흡착에너지",
            yaxis_title="흡착에너지 (eV)",
            height=500,
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

        # 각 후보별 해석
        st.markdown("---")
        st.subheader("📝 각 후보별 해석")
        for r in results:
            with st.expander(f"#{r['rank']} 조성 (O={r['composition']['O']:.3f}, F={r['composition']['F']:.3f}, OH={r['composition']['OH']:.3f})"):
                st.markdown(f"**CO₂ 예측:** {r['mean_CO2']:.4f} ± {r['std_CO2']:.4f} eV ({r['uncertainty_level']} Uncertainty)")
                st.markdown(f"**이유:** {r['reason']}")

        # 다운로드
        st.subheader("📥 결과 다운로드")
        download_promise_csv(result_record)

        st.success("분석 결과가 세션 기록에 저장되었습니다.")


def render_recommend_dft():
    """기능 2: DFT 계산 후보 추천."""
    st.title("🔬 DFT 계산 후보 추천")
    st.markdown("""
    모델이 현재 잘 모르는 조성 공간 영역을 찾아, 다음 DFT 계산 대상으로 검토할 조성을 추천합니다.

    **두 가지 방식으로 후보를 탐색합니다:**
    1. **UCB 기반**: CO₂ 흡착 잠재력 + Uncertainty 보너스로 점수화 (탐색 중심)
    2. **Uncertainty 중심**: 순수하게 예측 std가 큰 지점을 찾음
    """)

    st.subheader("⚙️ 추천 기준 설정 (사이드바에서 조절 가능)")
    c1, c2 = st.columns(2)
    with c1:
        st.metric("UCB 계수 (k)", k_ucb)
    with c2:
        st.metric("Uncertainty 임계값 (eV)", threshold_std)

    st.markdown("""
    **UCB 점수:** `score = −mean_CO₂ + k × std_CO₂`  
    - k가 클수록 Uncertainty를 더 중시 (탐색 강화)
    - 이 점수는 '흡착에 유리한 조성'을 찾는 점수가 아니라 '모델이 잘 모르는 지점'을 찾는 점수입니다.
    """)

    # 실행
    st.subheader("📊 DFT 후보 추천 실행")
    top_n = st.number_input("추천 개수", min_value=1, max_value=20, value=5, step=1, key="dft_topn")

    if st.button("🔬 DFT 후보 추천", type="primary", key="dft_run"):
        summary = model.get_data_summary(gpr)
        if not summary["per_gas"]["CO2"]["model_exists"]:
            st.error("CO₂ 모델이 없습니다. 흡착 데이터를 입력하고 재학습해주세요.")
            st.stop()

        # 두 방식 결과
        ucb_results = model.recommend_next_dft_candidates(
            gpr, top_n=top_n, k=k_ucb
        )
        unc_results = model.find_high_uncertainty_compositions(
            gpr, threshold_std=threshold_std, top_n=top_n
        )

        # 결과 저장
        result_record = {
            "type": "dft_recommendation",
            "k_ucb": k_ucb,
            "threshold_std": threshold_std,
            "top_n": top_n,
            "ucb_results": ucb_results,
            "unc_results": unc_results,
        }
        add_to_session_history(f"DFT 후보 추천 (k={k_ucb}, threshold={threshold_std}, top_n={top_n})", "dft", result_record)

        # --- 결과 표시 ---
        st.markdown("---")

        # 경고 문구
        st.info(model.make_recommendation_caveat(is_promising=False))

        # 방식 1: UCB
        st.subheader("방식 1: UCB 기반 추천 (탐색 중심)")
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

            # 그래프
            fig = go.Figure()
            labels = [f"#{r['rank']}\nO={r['composition']['O']:.2f}\nF={r['composition']['F']:.2f}" for r in ucb_results]
            fig.add_trace(go.Bar(
                x=labels,
                y=[r["mean_CO2"] for r in ucb_results],
                error_y=dict(type="data", array=[r["std_CO2"] for r in ucb_results], visible=True),
                marker_color="coral",
                name="CO₂ 예측값",
            ))
            fig.update_layout(
                title=f"UCB 기반 상위 {top_n}개 DFT 후보 — CO₂ 예측 흡착에너지",
                yaxis_title="흡착에너지 (eV)",
                height=450,
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)

            for r in ucb_results:
                with st.expander(f"#{r['rank']} 조성 (O={r['composition']['O']:.3f}, F={r['composition']['F']:.3f}, OH={r['composition']['OH']:.3f})"):
                    st.markdown(f"**CO₂ 예측:** {r['mean_CO2']:.4f} ± {r['std_CO2']:.4f} eV")
                    st.markdown(f"**UCB 점수:** {r['score']:.4f} (k={k_ucb})")
                    st.markdown(f"**이유:** {r['reason']}")

        # 방식 2: Uncertainty 중심
        st.markdown("---")
        st.subheader(f"방식 2: Uncertainty 중심 추천 (임계값 ≥ {threshold_std} eV)")

        if not unc_results:
            st.warning("Uncertainty 중심 추천 결과를 생성할 수 없습니다. 임계값을 낮춰보세요.")
        else:
            unc_data = []
            for r in unc_results:
                unc_data.append({
                    "순위": r.get("rank", unc_results.index(r) + 1),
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

            # 그래프: 기체별 Uncertainty 막대
            fig = go.Figure()
            for gas in model.VALID_GASES:
                gas_results = [r for r in unc_results if r["gas"] == gas]
                if gas_results:
                    fig.add_trace(go.Bar(
                        x=[f"#{i+1}" for i in range(len(gas_results))],
                        y=[r["std"] for r in gas_results],
                        name=gas,
                    ))
            fig.update_layout(
                title=f"Uncertainty 중심 상위 조성 — 기체별 예측 std",
                yaxis_title="예측 표준편차 (eV)",
                height=400,
                showlegend=True,
            )
            st.plotly_chart(fig, use_container_width=True)

        # 두 방식의 차이 설명
        st.markdown("---")
        st.subheader("📐 두 방식의 차이")
        st.markdown("""
        | 기준 | UCB 방식 | Uncertainty 중심 방식 |
        |------|----------|---------------------|
        | 점수 | −mean_CO₂ + k×std_CO₂ | std (순수 Uncertainty) |
        | 초점 | 흡착 잠재력 + Uncertainty | Uncertainty만 |
        | 상위 결과 | 흡착이 어느 정도 강하게 예측되면서도 불확실한 지점 | 흡착 강도와 무관하게 '모델이 모르는 지점' |
        | 용도 | 탐색 + 약간의 활용 균형 | 순수 탐색 (모델 개선용) |
        """)

        # 다운로드
        st.subheader("📥 결과 다운로드")
        download_dft_csv(result_record)

        st.success("분석 결과가 세션 기록에 저장되었습니다.")


def render_download():
    """다운로드 화면: 개별 CSV + 종합 보고서."""
    st.title("📥 다운로드")
    st.markdown("""
    현재 세션에서 수행한 분석 결과를 다운로드할 수 있습니다.

    - **개별 CSV**: 각 기능별 분석 결과
    - **종합 보고서**: 현재 세션의 모든 분석 결과를 모은 HTML 보고서
    """)

    # 세션 기록 표시
    if not st.session_state.analysis_results:
        st.warning("현재 세션에서 수행한 분석이 없습니다. 먼저 기능을 실행해주세요.")
        st.info("사이드바에서 기능을 선택하고 실행하면 here에 기록이 쌓입니다.")
    else:
        st.subheader("📋 세션 분석 기록")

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

        st.markdown("---")

        # 개별 다운로드 버튼
        st.subheader("📄 개별 결과 다운로드")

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

        st.markdown("---")

        # 종합 보고서 다운로드
        st.subheader("📑 종합 보고서 (HTML)")
        st.markdown("""
        현재 세션의 모든 분석 결과를 하나의 HTML 보고서로 다운로드합니다.
        """)

        if st.button("📑 종합 보고서 다운로드", type="primary"):
            html_content = generate_comprehensive_report(st.session_state.analysis_results)
            st.download_button(
                label="📑 보고서 다운로드 (HTML)",
                data=html_content,
                file_name=f"co2-mxene-report-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.html",
                mime="text/html",
            )


# ============================================================
# 5. CSV 다운로드 헬퍼 함수
# ============================================================

def download_prediction_csv(record):
    """예측 결과 CSV 다운로드 (개별 함수 호출용)."""
    df = pd.DataFrame([{
        "조성": record["composition_label"],
        "기체": record["gas"],
        "예측 흡착에너지 (eV)": record["mean"],
        "Uncertainty (eV)": record["std"],
        "Uncertainty 수준": record["uncertainty_level"],
        "timestamp": record.get("timestamp", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    }])
    csv = df.to_csv(index=False)
    st.download_button(
        "🔮 예측 결과 CSV 다운로드",
        data=csv,
        file_name=f"prediction_{record['gas']}_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
        mime="text/csv",
    )


def download_comparison_csv(record):
    """비교 결과 CSV 다운로드."""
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
    csv = df.to_csv(index=False)
    st.download_button(
        "⚖️ 비교 결과 CSV 다운로드",
        data=csv,
        file_name=f"comparison_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
        mime="text/csv",
    )


def download_promise_csv(record):
    """유망 조성 추천 CSV 다운로드."""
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
            "가중치_w_sel": record.get("w_sel", w_sel),
            "가중치_w_unc": record.get("w_unc", w_unc),
        })
    df = pd.DataFrame(rows)
    csv = df.to_csv(index=False)
    st.download_button(
        "⭐ 유망 조성 CSV 다운로드",
        data=csv,
        file_name=f"promise_rec_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.csv",
        mime="text/csv",
    )


def generate_prediction_csv(all_results):
    """세션 내 모든 예측 결과를 CSV로 생성."""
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
        return pd.DataFrame(rows).to_csv(index=False)
    return "timestamp,composition,gas,mean,std,uncertainty_level\n"


def generate_comparison_csv(all_results):
    """세션 내 모든 비교 결과를 CSV로 생성."""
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
        return pd.DataFrame(rows).to_csv(index=False)
    return "timestamp,composition,gas,mean,std,co2_vs_h2o,co2_vs_so2\n"


def generate_promise_csv(all_results):
    """세션 내 모든 유망 조성 추천 결과를 CSV로 생성."""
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
                    "w_sel": r.get("w_sel", w_sel),
                    "w_unc": r.get("w_unc", w_unc),
                })
    if rows:
        return pd.DataFrame(rows).to_csv(index=False)
    return "rank,O,F,OH,mean_CO2,std_CO2,uncertainty_level,mean_H2O,mean_SO2,rel_h2o,rel_so2,score,w_sel,w_unc\n"


def generate_dft_csv(all_results):
    """세션 내 모든 DFT 후보 추천 결과를 CSV로 생성."""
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
                    "threshold": r.get("threshold_std", threshold_std),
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
        return pd.DataFrame(rows).to_csv(index=False)
    return "method,rank,O,F,OH,mean,std,uncertainty_level\n"


# ============================================================
# 6. 종합 보고서 생성
# ============================================================

def generate_comprehensive_report(all_results):
    """
    현재 세션의 모든 분석 결과를 HTML 보고서로 생성.
    표 + 불확실성 주의사항 + 해석 참고 포함.
    """
    now = datetime.datetime.now().strftime("%Y년 %m월 %d일 %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>CO₂ MXene 탐색기 — 분석 보고서</title>
<style>
body {{ font-family: 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif; margin: 40px; color: #333; }}
h1 {{ color: #1a5276; border-bottom: 2px solid #1a5276; padding-bottom: 10px; }}
h2 {{ color: #2471a3; margin-top: 30px; }}
table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
th, td {{ border: 1px solid #bbb; padding: 8px 12px; text-align: center; }}
th {{ background-color: #1a5276; color: white; }}
tr:nth-child(even) {{ background-color: #f2f2f2; }}
.info {{ background-color: #eaf2f8; border-left: 4px solid #2471a3; padding: 12px; margin: 15px 0; }}
.warning {{ background-color: #fef9e7; border-left: 4px solid #f39c12; padding: 12px; margin: 15px 0; }}
.meta {{ color: #777; font-size: 0.9em; margin-bottom: 20px; }}
</style>
</head>
<body>

<h1>🌍 CO₂ MXene 탐색기 — 분석 보고서</h1>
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
            # Uncertainty 요약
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
<hr style="margin-top: 40px;">
<p style="color: #777; font-size: 0.85em;">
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
# 3. 화면 렌더링 (모든 함수 정의 후 호출)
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


# ============================================================
# 7. 실행 안내 (앱 시작 시 콘솔에 출력)
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("CO₂ MXene 탐색기 — Streamlit 웹 서비스")
    print("=" * 60)
    print(f"데이터 폴더: {os.path.abspath(model.DATA_DIR)}")
    print(f"조성 파일: {model.COMPOSITIONS_FILE}")
    print(f"흡착 데이터 파일: {model.ADSORPTION_FILE}")
    print("=" * 60)
    print("Streamlit 실행: streamlit run app.py")
    print("기본 주소: http://localhost:8501")
    print("=" * 60)