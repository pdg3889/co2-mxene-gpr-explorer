# ============================================================
# model.py
# CO₂ 포집 소재 탐색 서비스의 데이터 & GPR 모델 계층
# ============================================================
# 역할:
#   1. compositions.json, adsorption.csv 로딩
#   2. 데이터 검증 (분율 합=1, 기체 종류, 숫자, 중복)
#   3. 기체별(CO2, H2O, SO2) GPR 모델 학습/예측/재학습
#   4. 조성 추천 (기능1: 유망 조성, 기능2: DFT 후보)
#   5. 불확실성 분류 및 주의사항 문구 생성
#
# 코딩 경험이 적으신 분을 위해 각 함수마다
#   - 무슨 입력받는지 / 무슨 출력 내는지
#   - 왜 이렇게 설계했는지
# 를 주석으로 남겼습니다.
# ============================================================

import json
import os
import numpy as np
import pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import (
    RBF,
    WhiteKernel,
    ConstantKernel as C,
)


# ============================================================
# 1. 경로 및 상수
# ============================================================

_HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(_HERE, "data")

COMPOSITIONS_FILE = os.path.join(DATA_DIR, "compositions.json")
ADSORPTION_FILE   = os.path.join(DATA_DIR, "adsorption.csv")

# 기체 목록 (초기 고정). 기체 추가 시 여기서 수정.
VALID_GASES = ["CO2", "H2O", "SO2"]

# 조성 분율을 구성하는 원소/기 그룹 (고정)
ELEMENTS = ["O", "F", "OH"]


# ------------------------------------------------------------
# 불확실성 3단계 기준 (임시값 — 실제 데이터로 학습/검증 후 조정)
# ------------------------------------------------------------
# GPR 예측의 표준편차(std)가 어느 정도일 때
# "낮음 / 중간 / 높음"으로 분류할지 정하는 임계값.
# 현재는 시연 준비 단계의 임시값이며,
# 실제 DFT 데이터로 모델을 학습한 뒤 std 분포를 보고 조정해야 함.
UNCERTAINTY_LOW_MAX  = 0.05   # std < 0.05  → 비교적 낮음
UNCERTAINTY_MID_MAX  = 0.15   # std < 0.15  → 중간
# std >= 0.15                      → 높음


# ------------------------------------------------------------
# 유망 조성 추천(기능 1) 기본 가중치 (외부에서 조절 가능)
# ------------------------------------------------------------
DEFAULT_W_SEL  = 1.0   # 선택성 보너스 가중치
DEFAULT_W_UNC  = 0.5   # 불확실성 페널티 가중치


# ------------------------------------------------------------
# 추가 DFT 후보 추천(기능 2) UCB 기본 계수
# ------------------------------------------------------------
DEFAULT_K_UCB  = 1.0   # UCB에서 불확실성 보너스 계수


# ============================================================
# 2. 데이터 로딩
# ============================================================

def load_compositions():
    """
    입력: 없음
    출력: list of dict
          각 dict = {"id","name","O","F","OH","description"}
    하는 일:
      - compositions.json을 읽어 조성 목록으로 반환.
      - app 전체에서 "어떤 조성이 정의돼 있는가"의 기준.
    """
    with open(COMPOSITIONS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["compositions"]


def load_adsorption_data():
    """
    입력: 없음
    출력: pandas DataFrame
          열: composition_id, gas, adsorption_energy_eV, notes
    하는 일:
      - adsorption.csv를 읽어 표(DataFrame)로 반환.
      - 파일이 아직 없으면 빈 DataFrame(열만 있는 상태) 반환.
      - adsorption_energy_eV가 비어 있는 행은 학습에서 제외됨.
    """
    if not os.path.exists(ADSORPTION_FILE):
        return pd.DataFrame(
            columns=["composition_id", "gas", "adsorption_energy_eV", "notes"]
        )
    df = pd.read_csv(ADSORPTION_FILE)
    return df


# ============================================================
# 3. 검증
# ============================================================

def validate_composition(comp):
    """
    입력: composition dict
    출력: (bool, str)  → (통과 여부, 메시지)
    검증:
      - O+F+OH 합이 1 (여유 0.01)
      - 각 분율이 0~1 범위
    """
    total = comp["O"] + comp["F"] + comp["OH"]
    if abs(total - 1.0) > 0.01:
        return False, f"조성 분율 합이 1이 아닙니다 (현재 {total:.4f})"
    for el in ELEMENTS:
        val = comp[el]
        if val < 0 or val > 1:
            return False, f"{el} 분율이 0~1 범위를 벗어납니다 ({val})"
    return True, "OK"


def validate_adsorption_row(row, compositions):
    """
    입력:
      - row: dict 또는 pandas Series (흡착 데이터 한 행)
      - compositions: 조성 목록 (list of dict)
    출력: (bool, str)
    검증:
      - composition_id가 실제 정의된 조성인지
      - gas가 VALID_GASES에 속하는지
      - adsorption_energy_eV가 숫자로 변환 가능한지
    """
    cid = row["composition_id"]
    gas = row["gas"]
    energy = row["adsorption_energy_eV"]

    comp_map = {c["id"]: c for c in compositions}
    if cid not in comp_map:
        return False, f"존재하지 않는 조성 ID입니다: {cid}"
    if gas not in VALID_GASES:
        return False, f"정의되지 않은 기체입니다: {gas} (허용: {VALID_GASES})"
    try:
        float(energy)
    except (ValueError, TypeError):
        return False, f"흡착에너지가 숫자가 아닙니다: {energy}"
    return True, "OK"


def check_duplicate(df, new_row_dict):
    """
    입력:
      - df: 현재 adsorption DataFrame
      - new_row_dict: 새로 추가할 행
    출력: (bool, str)
    하는 일:
      - 같은 composition_id + gas 조합이 이미 있는지 확인.
    """
    cid = new_row_dict["composition_id"]
    gas = new_row_dict["gas"]
    existing = df[(df["composition_id"] == cid) & (df["gas"] == gas)]
    if len(existing) > 0:
        return False, f"이미 등록된 조합입니다: {cid} + {gas}"
    return True, "OK"


# ============================================================
# 4. 불확실성 레벨 분류 & 주의사항 문구 생성
# ============================================================

def classify_uncertainty_level(std, low_max=UNCERTAINTY_LOW_MAX,
                               mid_max=UNCERTAINTY_MID_MAX):
    """
    입력:
      - std: 예측 표준편차 (eV)
      - low_max, mid_max: 임계값 (기본은 모듈 상수, 외부에서 override 가능)
    출력: str  → "낮음" / "중간" / "높음"

    하는 일:
      - std를 3단계로 분류.
      - 임계값은 현재는 임시 고정값이며, 실제 데이터 학습 후
        앱 또는 이 상수를 조정해 세분화 가능.
    """
    if std < low_max:
        return "낮음"
    elif std < mid_max:
        return "중간"
    else:
        return "높음"


def make_prediction_caveat(std, composition_id=None):
    """
    입력:
      - std: 예측 표준편차 (eV)
      - composition_id: (선택) 조성 ID — 있으면 "이 조성은" 형태로 구체화
    출력: str  → 사용자에게 보여줄 주의사항 문구

    하는 일:
      - 데이터 7개/기체 한계를 반영한 기본 문구 + 불확실성 레벨별 문구 생성.
      - 앱 화면의 예측 결과 하단에 함께 표시하기 위한 용도.
    """
    level = classify_uncertainty_level(std)
    cid_str = f" ({composition_id})" if composition_id else ""

    base = (
        "현재 모델은 7개 대표 조성(O·F·OH 조성비 7종) 데이터로 학습되어 있으며, "
        "학습 데이터와 조성 공간이 먼 지점일수록 예측 불확실성이 커집니다. "
        "이 예측은 DFT 계산을 대체하지 않으며, 실제 흡착 특성은 DFT 계산 및 실험으로 확인해야 합니다."
    )

    if level == "높음":
        detail = (
            f"예측 표준편차 {std:.3f} eV로 불확실성이 큰 편입니다. "
            f"예측값만으로 판단하지 말고 추가 DFT 계산 후보로 검토하세요."
        )
    elif level == "중간":
        detail = (
            f"예측 표준편차 {std:.3f} eV로 불확실성이 중간 수준입니다. "
            f"참고 자료로 활용하되, 결과 해석에 주의하세요."
        )
    else:
        detail = (
            f"예측 표준편차 {std:.3f} eV로 불확실성이 비교적 낮습니다. "
            f"다만 학습 데이터 규모가 작으므로 절대평가로 과신하지 마세요."
        )

    return f"[예측 참고]{cid_str} {detail}\n{base}"


def make_recommendation_caveat(is_promising=True):
    """
    입력:
      - is_promising: True면 기능 1(유망 조성), False면 기능 2(DFT 후보)
    출력: str  → 추천 결과 상단에 붙일 주의사항 요약

    하는 일:
      - 추천 결과 전체가 어떤 한계 위에 있는지 한 줄로 요약.
      - 앱에서 추천 결과 블록 앞에 표시.
    """
    if is_promising:
        purpose = (
            "아래 추천은 CO₂ 예측 흡착강도와 H₂O·SO₂ 대비 상대 지표, "
            "예측 불확실성을 함께 고려한 순위입니다. "
            "선택성 항목은 실제 선택도가 아니라 CO₂와 경쟁 기체의 예측 흡착에너지 차이를 보는 상대적 지표이며, "
            "가중치 설정에 따라 순위가 달라질 수 있습니다."
        )
    else:
        purpose = (
            "아래 추천은 예측Uncertainty가 큰 지점을 우선적으로 보여주는 탐색 중심 순위입니다. "
            "점수는 'CO₂ 흡착 잠재력 + 불확실성 보너스(UCB)' 방식이며, "
            "반드시 흡착에 유리한 조성만을 의미하지는 않습니다. "
            "모델이 현재 잘 모르는 영역을 찾는 용도로 보세요."
        )

    return (
        f"[추천 결과 해석 참고] 현재 학습 데이터는 기체별 7개 조성입니다. "
        f"추천 순위는 이 제한된 데이터 기반 예측으로 계산되며, 데이터 추가 시 결과가 달라질 수 있습니다.\n"
        f"{purpose}"
    )


# ============================================================
# 5. GPR 모델 관리자
# ============================================================

class GPRManager:
    """
    기체별 GPR 모델을 관리하는 클래스.

    입출력 흐름:
      load_all()              → 데이터 로딩
      train_all()             → 기체별 GPR 학습 (학습 데이터 부족 시 모델 없음)
      predict(gas, composition)       → 단일 기체 예측 (mean, std)
      predict_all_gases(composition)  → 한 조성에 대해 3기체 예측 일괄
    """

    def __init__(self):
        self.compositions = []          # 조성 목록
        self.df = pd.DataFrame()        # 흡착 데이터
        self.models = {}                # gas → GaussianProcessRegressor 또는 None

    # -------- 로딩 --------

    def load_all(self):
        """compositions.json + adsorption.csv 로딩 (앱 시작 시 1회)"""
        self.compositions = load_compositions()
        self.df = load_adsorption_data()

    def get_composition_by_id(self, cid):
        """조성 ID로 조성 dict 조회. 없으면 None."""
        for c in self.compositions:
            if c["id"] == cid:
                return c
        return None

    def get_composition_by_name(self, name):
        """조성 이름으로 조성 dict 조회 (부분 일치 지원). 없으면 None."""
        for c in self.compositions:
            if name.lower() in c["name"].lower():
                return c
        return None

    # -------- 학습용 X, y 준비 --------

    def get_Xy_for_gas(self, gas):
        """
        특정 기체용 학습 데이터 (X: n×3 분율, y: n개 흡착에너지) 반환.
        adsorption_energy_eV가 비어 있는 행은 학습에서 자동 제외.
        데이터가 2개 미만이면 빈 배열 반환.
        """
        gas_df = self.df[self.df["gas"] == gas].copy()
        if len(gas_df) == 0:
            return np.empty((0, 3)), np.empty((0,))

        comp_map = {c["id"]: c for c in self.compositions}
        X_list, y_list = [], []
        for _, row in gas_df.iterrows():
            cid = row["composition_id"]
            if cid not in comp_map:
                continue
            energy = row["adsorption_energy_eV"]
            # 빈 값(빈 문자열, NaN)이면 학습에서 제외
            if energy == "" or (isinstance(energy, float) and np.isnan(energy)):
                continue
            comp = comp_map[cid]
            X_list.append([comp["O"], comp["F"], comp["OH"]])
            y_list.append(float(energy))
        X = np.array(X_list)
        y = np.array(y_list)
        return X, y

    # -------- 기체별 학습 --------

    def train_gas(self, gas, X=None, y=None):
        """
        기체별 GPR 모델 1개 학습 → self.models[gas] 저장.
        반환: (bool, msg)
        """
        if X is None or y is None:
            X, y = self.get_Xy_for_gas(gas)

        if len(X) < 2:
            self.models[gas] = None
            return False, f"{gas} 학습 데이터가 부족합니다 (현재 {len(X)}개)"

        # 커널: 상수*RBF + 화이트노이즈 (표준적 선택)
        kernel = (
            C(1.0, (1e-3, 1e3)) * RBF(length_scale=1.0, length_scale_bounds=(1e-3, 1e3))
            + WhiteKernel(noise_level=0.1, noise_level_bounds=(1e-4, 1e1))
        )

        gpr = GaussianProcessRegressor(
            kernel=kernel,
            alpha=1e-10,
            normalize_y=True,
            n_restarts_optimizer=5,
            random_state=42,
        )
        gpr.fit(X, y)
        self.models[gas] = gpr
        return True, f"{gas} GPR 학습 완료 (학습 데이터 {len(X)}개)"

    def train_all(self):
        """모든 기체 학습 → {gas: (bool, msg)} 반환"""
        return {gas: self.train_gas(gas) for gas in VALID_GASES}

    # -------- 예측 --------

    def predict(self, gas, composition):
        """
        특정 기체 + 조성 예측.
        composition: dict {"O":..,"F":..,"OH":..} 또는 리스트 [O,F,OH]
        반환: {"mean": float|None, "std": float|None,
                "model_exists": bool, "message": str}
        """
        if gas not in self.models or self.models[gas] is None:
            return {
                "mean": None, "std": None,
                "model_exists": False,
                "message": f"{gas} 모델이 없습니다. 흡착 데이터를 추가하고 재학습해주세요.",
            }

        if isinstance(composition, dict):
            x = np.array([[composition["O"], composition["F"], composition["OH"]]])
        else:
            x = np.array([composition])

        gpr = self.models[gas]
        mean, std = gpr.predict(x, return_std=True)
        return {
            "mean": float(mean[0]),
            "std": float(std[0]),
            "model_exists": True,
            "message": "예측 완료",
        }

    def predict_all_gases(self, composition):
        """한 조성 → 3기체 예측 결과 dict {gas: predict(gas, composition)}"""
        return {gas: self.predict(gas, composition) for gas in VALID_GASES}


# ============================================================
# 6. 조성 공간 샘플링
# ============================================================

def sample_composition_space(n_samples=300, method="grid"):
    """
    O+F+OH=1 제약 하에 조성 샘플 생성 → list of dict 반환.
    method: "grid" (격자) 또는 "random" (Dirichlet 랜덤).
    추천 함수가 이 샘플 각각에서 GPR 예측을 돌려 순위를 매김.
    """
    samples = []
    if method == "grid":
        approx_dim = max(1, int(n_samples ** 0.5))
        step = 1.0 / approx_dim
        for o in np.arange(0.0, 1.0 + 1e-9, step):
            for f in np.arange(0.0, 1.0 - o + 1e-9, step):
                oh = 1.0 - o - f
                if oh >= -1e-9:
                    samples.append({
                        "O": round(o, 6),
                        "F": round(f, 6),
                        "OH": round(max(oh, 0.0), 6),
                    })
    else:
        for _ in range(n_samples):
            v = np.random.dirichlet([1.0, 1.0, 1.0])
            samples.append({
                "O": float(v[0]),
                "F": float(v[1]),
                "OH": float(v[2]),
            })
    return samples[:n_samples]


# ============================================================
# 7. 기존 비교 함수 (유지)
# ============================================================

def compare_gases(gpr_manager, composition):
    """
    한 조성에 대해 3기체 예측값을 비교.
    반환 dict:
      - composition: 입력 조성
      - predictions: {gas: predict 결과}
      - co2_vs_h2o: mean_CO2 - mean_H2O (음수면 CO₂ 예측 흡착이 더 강함)
      - co2_vs_so2: mean_CO2 - mean_SO2
    주의:
      - co2_vs_h2o, co2_vs_so2는 "실제 선택도"가 아니라
        두 기체의 예측 흡착에너지 차이를 보는 상대적 지표.
    """
    preds = gpr_manager.predict_all_gases(composition)
    co2 = preds.get("CO2", {})
    h2o = preds.get("H2O", {})
    so2 = preds.get("SO2", {})

    def safe_mean(p):
        return p.get("mean") if p.get("model_exists") else None

    m_co2 = safe_mean(co2)
    m_h2o = safe_mean(h2o)
    m_so2 = safe_mean(so2)

    return {
        "composition": composition,
        "predictions": preds,
        "co2_vs_h2o": (m_co2 - m_h2o) if (m_co2 is not None and m_h2o is not None) else None,
        "co2_vs_so2": (m_co2 - m_so2) if (m_co2 is not None and m_so2 is not None) else None,
    }


# ============================================================
# 8. 기능 1 — 유망 조성 추천 (Promising Composition)
# ============================================================

def recommend_promising_compositions(
    gpr_manager,
    top_n=5,
    w_sel=DEFAULT_W_SEL,
    w_unc=DEFAULT_W_UNC,
):
    """
    CO₂ 포집 소재로 유망할 가능성이 있는 조성을 추천한다.

    목적:
      - 단순히 CO₂ 흡착이 강한 조성이 아니라,
        CO₂가 H₂O·SO₂ 대비 상대적으로 유리할 것으로 예측되는 조성을 찾는다.
      - 예측 불확실성도 함께 고려하여, 불확실성이 너무 큰 조성은 점수가 낮아진다.

    점수 설계 (유의사항 포함):
      score = -mean_CO2
            + w_sel * max(0, mean_H2O - mean_CO2)
            + w_sel * max(0, mean_SO2 - mean_CO2)
            - w_unc * std_CO2

      각 항의 의미:
        - -mean_CO2
            CO₂ 흡착 강도 지표. mean_CO2가 더 음의 값일수록(더 강한 흡착일수록)
            이 항이 커져 점수가 높아진다.
            "흡착에너지가 낮을수록 흡착이 강하다"는 관례(음의 값 = 강한 흡착) 기준.

        - max(0, mean_H2O - mean_CO2)
            CO₂와 H₂O의 예측 흡착에너지 차이를 보는 **상대적 지표**.
            mean_CO2 < mean_H2O (CO₂가 더 강하게 흡착될 예측)이면 양수 → 보너스.
            mean_CO2 >= mean_H2O이면 0 → 보너스 없음.
            *** 이것은 실제 선택도(selectivity)가 아니다 ***
            실제 선택도는 흡착량 비율 등으로 계산해야 하며,
            여기서는 단순히 "두 기체의 예측 흡착에너지 중 어느 쪽이 더 음의 값인가"만 본다.

        - max(0, mean_SO2 - mean_CO2)
            위와 동일 논리, SO₂ 대비 상대 지표.

        - - w_unc * std_CO2
            CO₂ 예측 불확실성이 높을수록 점수를 낮추는 페널티.
            불확실성이 너무 큰 조성은 '유망 후보'로 추천하기 어렵기 때문.

    가중치:
      - w_sel (기본 1.0): 선택성 상대 지표의 반영 강도.
        클수록 선택성 차이가 순위를 더 좌우한다.
      - w_unc (기본 0.5): 불확실성 페널티 강도.
        클수록 불확실한 조성이 더 많이 걸러진다.
      앱(app.py)에서 이 값을 사용자가 조절할 수 있도록 설계된다.

    반환 (list of dict, 순위 높은 순):
      [
        {
          "rank": 1,
          "composition": {"O": 0.5, "F": 0.5, "OH": 0.0},
          "mean_CO2": -0.72, "std_CO2": 0.08,
          "mean_H2O": -0.31, "std_H2O": 0.07,
          "mean_SO2": -0.55, "std_SO2": 0.09,
          # 상대 지표 (실제 선택도 아님)
          "rel_h2o": -0.41,   # mean_H2O - mean_CO2  (양수면 CO₂ 유리)
          "rel_so2": -0.17,   # mean_SO2 - mean_CO2
          "score": 0.83,
          "uncertainty_level": "낮음",   # classify_uncertainty_level(std_CO2)
          "caveat": "...",                # make_prediction_caveat(...)
          "reason": "..."
        },
        ...
      ]

    참고:
      - 데이터가 충분하지 않으면(7개/기체) 예측 자체의 신뢰도가 제한적이므로,
        추천 순위는 "현재 데이터 기반 잠정적 판단"으로 해석해야 한다.
        이 점은 make_recommendation_caveat(...) 문구로 함께 전달한다.
    """

    # CO₂ 모델이 없으면 추천 불가
    gpr_co2 = gpr_manager.models.get("CO2")
    if gpr_co2 is None:
        return []

    # 조성 공간 샘플링 후 3기체 예측 일괄 수행
    samples = sample_composition_space(n_samples=300, method="grid")
    preds = [gpr_manager.predict_all_gases(s) for s in samples]

    results = []
    for i, s in enumerate(samples):
        p = preds[i]

        co2 = p.get("CO2", {})
        h2o = p.get("H2O", {})
        so2 = p.get("SO2", {})

        # 모델이 없는 기체가 하나라도 있으면 이 샘플은 건너뜀
        if not (co2.get("model_exists") and h2o.get("model_exists") and so2.get("model_exists")):
            continue

        m_co2 = co2["mean"]
        s_co2 = co2["std"]
        m_h2o = h2o["mean"]
        m_so2 = so2["mean"]

        # 상대 지표 (실제 선택도 아님)
        rel_h2o = m_h2o - m_co2   # 양수 → CO₂가 H₂O보다 강하게 흡착 예측
        rel_so2 = m_so2 - m_co2   # 양수 → CO₂가 SO₂보다 강하게 흡착 예측

        # 점수 계산
        score = (
            -m_co2
            + w_sel * max(0.0, rel_h2o)
            + w_sel * max(0.0, rel_so2)
            - w_unc * s_co2
        )

        results.append({
            "composition": s,
            "mean_CO2": m_co2,
            "std_CO2": s_co2,
            "mean_H2O": m_h2o,
            "std_H2O": h2o["std"],
            "mean_SO2": m_so2,
            "std_SO2": so2["std"],
            "rel_h2o": rel_h2o,
            "rel_so2": rel_so2,
            "score": score,
        })

    # 점수 기준 내림차순 정렬
    results.sort(key=lambda r: r["score"], reverse=True)

    # 상위 top_n에 순위, 불확실성 레벨, 주의사항, 이유 필드 추가
    for idx, r in enumerate(results[:top_n]):
        r["rank"] = idx + 1
        r["uncertainty_level"] = classify_uncertainty_level(r["std_CO2"])
        r["caveat"] = make_prediction_caveat(r["std_CO2"], composition_id=None)
        r["reason"] = _build_promising_reason(r, w_sel, w_unc)

    return results[:top_n]


def _build_promising_reason(r, w_sel, w_unc):
    """
    유망 조성 추천 결과 한 건에 대한 해석 문구 생성 (내부 헬퍼).
    - score 식에 들어간 각 항의 기여 방향을 말로 풀어서 설명.
    - 선택성 항목이 '실제 선택도'가 아님을 분명히 언급.
    """
    parts = []
    parts.append(
        f"CO₂ 예측 흡착에너지는 {r['mean_CO2']:.3f} eV (불확: ±{r['std_CO2']:.3f} eV)."
    )

    # 선택성 상대 지표 해석
    if r["rel_h2o"] > 0:
        parts.append(
            f"H₂O 대비 상대 지표: {r['rel_h2o']:.3f} eV (양수 → CO₂가 H₂O보다 강하게 흡착될 예측)."
        )
    else:
        parts.append(
            f"H₂O 대비 상대 지표: {r['rel_h2o']:.3f} eV (0 이하 → CO₂가 H₂O보다 유리하지 않을 수 있음)."
        )

    if r["rel_so2"] > 0:
        parts.append(
            f"SO₂ 대비 상대 지표: {r['rel_so2']:.3f} eV (양수 → CO₂가 SO₂보다 강하게 흡착될 예측)."
        )
    else:
        parts.append(
            f"SO₂ 대비 상대 지표: {r['rel_so2']:.3f} eV (0 이하 → CO₂가 SO₂보다 유리하지 않을 수 있음)."
        )

    # 불확실성 해석
    if r["uncertainty_level"] == "높음":
        parts.append(
            f"예측Uncertainty가 높아({r['std_CO2']:.3f} eV) 이 결과는 잠정적 참고치로만 봐야 한다."
        )
    elif r["uncertainty_level"] == "중간":
        parts.append(
            f"예측Uncertainty가 중간 수준({r['std_CO2']:.3f} eV)이므로 해석에 주의가 필요하다."
        )
    else:
        parts.append(
            f"예측Uncertainty가 비교적 낮은 편({r['std_CO2']:.3f} eV)이나, 학습 데이터 규모가 작아 과신은 금물이다."
        )

    parts.append(
        "위 선택성 항목은 실제 선택도가 아니라 CO₂와 경쟁 기체의 예측 흡착에너지 차이 기반 상대 지표이며, "
        "가중치(w_sel, w_unc) 설정에 따라 순위가 달라질 수 있다."
    )

    return " ".join(parts)


# ============================================================
# 9. 기능 2 — 추가 DFT 계산 후보 추천 (Next DFT Candidate)
# ============================================================

def recommend_next_dft_candidates(
    gpr_manager,
    top_n=5,
    k=DEFAULT_K_UCB,
):
    """
    다음 DFT 계산 대상으로 검토할 조성을 탐색 중심(exploration)으로 추천한다.

    목적:
      - 모델이 현재 잘 모르는 조성 공간 영역을 찾는 것.
      - "CO₂ 흡착이 좋을 것 같은데 아직 불확실성이 큰 지점"을 UCB 방식으로 점수화.

    점수 설계 (UCB 스타일):
      score = -mean_CO2 + k * std_CO2

        - -mean_CO2
            CO₂ 흡착 강도 지표. 더 강한 흡착 예측일수록 점수↑.
        - + k * std_CO2
            불확실성 보너스. std가 클수록 점수가 커진다 (탐색 장려).
            k가 클수록 불확실성을 더 중시.

    주의:
      - 이 점수는 "흡착에 유리한 조성"을 찾는 점수가 아니다.
        불확실해서 아직 모르는 지점을 찾는 점수다.
      - UCB 점수가 높다고 해서 해당 조성이 실제로 CO₂ 흡착에 유리하다는 뜻은 아니다.
        오히려 "모르는 지점"이므로 결과를 보고 연구자가 계산 여부를 판단해야 한다.
      - 기체별 학습 데이터가 7개뿐이므로, 이 추천도 제한적 데이터 기반임을 유의해야 한다.

    반환 (list of dict, 순위 높은 순):
      [
        {
          "rank": 1,
          "composition": {"O": ..., "F": ..., "OH": ...},
          "mean_CO2": -0.60, "std_CO2": 0.18,
          "score": 0.78,          # -mean_CO2 + k*std_CO2
          "uncertainty_level": "높음",
          "caveat": "...",
          "reason": "CO₂ 예측 흡착이 어느 정도 강하고 Uncertainty도 커서, 계산 시 모델 개선에 도움될 수 있음. 단, 예측Uncertainty가 높으므로 실제값은 다를 수 있음."
        },
        ...
      ]
    """

    gpr_co2 = gpr_manager.models.get("CO2")
    if gpr_co2 is None:
        return []

    samples = sample_composition_space(n_samples=300, method="grid")
    preds = [gpr_manager.predict_all_gases(s) for s in samples]

    results = []
    for i, s in enumerate(samples):
        p = preds[i]
        co2 = p.get("CO2", {})
        if not co2.get("model_exists"):
            continue

        m_co2 = co2["mean"]
        s_co2 = co2["std"]

        score = -m_co2 + k * s_co2

        results.append({
            "composition": s,
            "mean_CO2": m_co2,
            "std_CO2": s_co2,
            "score": score,
        })

    results.sort(key=lambda r: r["score"], reverse=True)

    for idx, r in enumerate(results[:top_n]):
        r["rank"] = idx + 1
        r["uncertainty_level"] = classify_uncertainty_level(r["std_CO2"])
        r["caveat"] = make_prediction_caveat(r["std_CO2"], composition_id=None)
        r["reason"] = _build_ucb_reason(r, k)

    return results[:top_n]


def _build_ucb_reason(r, k):
    """
    UCB 기반 DFT 후보 추천 결과의 해석 문구 생성 (내부 헬퍼).
    - UCB 점수의 두 구성 요소(흡착 강도 + 불확실성 보너스) 기여도를 설명.
    - 이 추천이 '유망 조성'이 아니라 '탐색 대상'임을 분명히 밝힘.
    """
    parts = []
    parts.append(
        f"CO₂ 예측 흡착에너지는 {r['mean_CO2']:.3f} eV (불확: ±{r['std_CO2']:.3f} eV)."
    )
    parts.append(
        f"UCB 점수 = -mean_CO2 + {k} * std_CO2 = {r['score']:.3f} 점."
    )
    parts.append(
        f" Uncertainty 보너스({k} * {r['std_CO2']:.3f} = {k * r['std_CO2']:.3f})가 점수에 포함되어 있어, "
        f"상대적으로 불확실성이 큰 지점이 상위에 오른 것이다."
    )
    if r["uncertainty_level"] == "높음":
        parts.append(
            f"예측Uncertainty가 높아({r['std_CO2']:.3f} eV) 현재 데이터만으로 실제 흡착 특성을 판단하기 어렵다. "
            f"DFT 계산을 통해 모델을 개선하기에 적합한 후보지점이다."
        )
    else:
        parts.append(
            f"예측Uncertainty가 {r['uncertainty_level']} 수준({r['std_CO2']:.3f} eV)."
        )
    parts.append(
        "이 추천은 '흡착에 유리한 조성'이 아니라 '모델이 잘 모르는 지점(탐색 대상)'을 찾는 용도다. "
        "실제 CO₂ 흡착 유리 여부는 DFT 계산으로 확인해야 한다."
    )
    return " ".join(parts)


# ============================================================
# 10. 불확실성 중심 후보 탐색 (기능 2의 또 다른 접근 — 유지/확장)
# ============================================================

def find_high_uncertainty_compositions(
    gpr_manager,
    threshold_std=0.05,
    top_n=5,
):
    """
    예측 불확실성(std)이 threshold_std 이상인 조성 중
    std가 큰 순서로 상위 top_n을 찾는다.

    접근 방식:
      - UCB(흡착강도+불확실성)와 달리, 순수하게 '모르는 지점'을 찾는다.
      - CO₂, H₂O, SO₂ 각각에 대해 std 기준으로 찾고,
        기체 정보까지 함께 반환한다.

    반환 (list of dict):
      [
        {
          "composition": {"O":..., "F":..., "OH":...},
          "gas": "CO2",
          "mean": -0.55,
          "std": 0.18,
          "uncertainty_level": "높음"
        },
        ...
      ]
    """
    results = []
    for gas in VALID_GASES:
        gpr = gpr_manager.models.get(gas)
        if gpr is None:
            continue
        samples = sample_composition_space(n_samples=200, method="random")
        X = np.array([[s["O"], s["F"], s["OH"]] for s in samples])
        mean, std = gpr.predict(X, return_std=True)
        for i, s in enumerate(samples):
            if std[i] >= threshold_std:
                results.append({
                    "composition": s,
                    "gas": gas,
                    "mean": float(mean[i]),
                    "std": float(std[i]),
                    "uncertainty_level": classify_uncertainty_level(float(std[i])),
                })
    results.sort(key=lambda r: r["std"], reverse=True)
    return results[:top_n]


# ============================================================
# 11. 데이터 추가 & 재학습
# ============================================================

def add_data_and_retrain(gpr_manager, new_row_dict):
    """
    새 흡착 데이터 행 추가 + 해당 기체 모델 재학습.
    new_row_dict 예:
      {"composition_id": "C8", "gas": "CO2",
       "adsorption_energy_eV": -0.85, "notes": "신규 DFT"}

    반환: (bool, msg)
    처리 순서:
      1) composition_id가 compositions.json에 존재하는지 확인
      2) 중복(composition_id+gas) 확인
      3) 행 유효성 검증
      4) df에 행 추가
      5) 해당 기체 재학습
    """
    cid = new_row_dict["composition_id"]
    gas = new_row_dict["gas"]

    # 1. 조성 존재 확인
    comp_map = {c["id"]: c for c in gpr_manager.compositions}
    if cid not in comp_map:
        return False, (
            f"조성 ID {cid}가 compositions.json에 정의되어 있지 않습니다. "
            f"먼저 조성을 추가해주세요."
        )

    # 2. 중복 확인
    ok, msg = check_duplicate(gpr_manager.df, new_row_dict)
    if not ok:
        return False, msg

    # 3. 유효성 검증
    ok, msg = validate_adsorption_row(new_row_dict, gpr_manager.compositions)
    if not ok:
        return False, msg

    # 4. df에 행 추가
    new_row = pd.DataFrame([new_row_dict])
    gpr_manager.df = pd.concat([gpr_manager.df, new_row], ignore_index=True)

    # 5. 해당 기체 재학습
    ok, msg = gpr_manager.train_gas(gas)
    if not ok:
        return False, f"데이터는 추가됐으나 {gas} 모델 재학습 실패: {msg}"

    count = len(gpr_manager.df[gpr_manager.df["gas"] == gas])
    return True, (
        f"데이터 추가 및 {gas} 모델 재학습 완료. "
        f"현재 {gas} 학습 데이터: {count}개."
    )


# ============================================================
# 12. 데이터 파일 템플릿 생성 (초기 1회)
# ============================================================

def initialize_data_files():
    """
    data/ 폴더에 compositions.json, adsorption.csv가 없으면 템플릿 생성.
    실제 DFT 수치는 넣지 않고 구조만 만든다.
    adsorption.csv의 adsorption_energy_eV 열은 빈칸으로 생성.
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(COMPOSITIONS_FILE):
        template = {
            "compositions": [
                {"id": "C1", "name": "O 100%",        "O": 1.0,      "F": 0.0,      "OH": 0.0,      "description": "산소 종결 표면"},
                {"id": "C2", "name": "F 100%",        "O": 0.0,      "F": 1.0,      "OH": 0.0,      "description": "불소 종결 표면"},
                {"id": "C3", "name": "OH 100%",       "O": 0.0,      "F": 0.0,      "OH": 1.0,      "description": "하이드록실 종결 표면"},
                {"id": "C4", "name": "O:OH=50:50",    "O": 0.5,      "F": 0.0,      "OH": 0.5,      "description": "산소와 하이드록실 혼합"},
                {"id": "C5", "name": "O:F=50:50",     "O": 0.5,      "F": 0.5,      "OH": 0.0,      "description": "산소와 불소 혼합"},
                {"id": "C6", "name": "F:OH=50:50",    "O": 0.0,      "F": 0.5,      "OH": 0.5,      "description": "불소와 하이드록실 혼합"},
                {"id": "C7", "name": "O:F:OH=1:1:1",  "O": 0.333333, "F": 0.333333, "OH": 0.333333, "description": "산소/불소/하이드록실 동등 혼합"},
            ]
        }
        with open(COMPOSITIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(template, f, indent=2, ensure_ascii=False)

    if not os.path.exists(ADSORPTION_FILE):
        rows = []
        for cid in ["C1","C2","C3","C4","C5","C6","C7"]:
            for gas in VALID_GASES:
                rows.append({
                    "composition_id": cid,
                    "gas": gas,
                    "adsorption_energy_eV": "",
                    "notes": "",
                })
        df = pd.DataFrame(rows)
        df.to_csv(ADSORPTION_FILE, index=False)


# ============================================================
# 13. 학습 데이터 요약 정보 (앱 화면용)
# ============================================================

def get_data_summary(gpr_manager):
    """
    앱 화면에 표시할 데이터 현황 요약 정보 생성.
    반환 dict:
      - total_rows: adsorption.csv 총 행 수
      - filled_rows: 흡착에너지가 채워진 행 수
      - per_gas: {gas: {"count": 학습 데이터 개수, "model_exists": bool}}
      - compositions_count: 정의된 조성 수
    """
    per_gas = {}
    for gas in VALID_GASES:
        X, y = gpr_manager.get_Xy_for_gas(gas)
        per_gas[gas] = {
            "count": len(X),
            "model_exists": gas in gpr_manager.models and gpr_manager.models[gas] is not None,
        }

    filled = 0
    for _, row in gpr_manager.df.iterrows():
        energy = row["adsorption_energy_eV"]
        if energy != "" and not (isinstance(energy, float) and np.isnan(energy)):
            filled += 1

    return {
        "total_rows": len(gpr_manager.df),
        "filled_rows": filled,
        "per_gas": per_gas,
        "compositions_count": len(gpr_manager.compositions),
    }