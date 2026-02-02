import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random
from geopy.distance import geodesic

# 페이지 설정
st.set_page_config(page_title="AI Flight Finder", layout="wide")

st.title("✈️ AI 최저가 항공권 파인더")
st.markdown("성수기 대비 **30% 이상 저렴**하고 현실적인 다구간 경로를 찾아줍니다.")

# 사이드바 설정
with st.sidebar:
    st.header("🔍 필터 설정")
    origin = st.text_input("출발 도시 (IATA)", value="ICN")
    budget = st.slider("예산 범위 (원)", 100000, 3000000, (500000, 1500000), 50000)
    st.divider()
    st.write("✅ **시스템 조건**")
    st.write("- 여행 기간: 1주일 (6~8일)")
    st.write("- In-Out 거리: 600km 이내")

# 메인 검색 버튼
if st.button("최적의 항공권 찾기", type="primary", use_container_width=True):
    with st.spinner('전 세계 항공권을 분석 중...'):
        # 시뮬레이션용 데이터
        mock_data = [
            {"in": "로마(FCO)", "out": "밀라노(MXP)", "price": 850000, "peak": 1800000, "in_geo": (41.9, 12.4), "out_geo": (45.4, 8.7)},
            {"in": "도쿄(NRT)", "out": "오사카(KIX)", "price": 320000, "peak": 600000, "in_geo": (35.7, 140.3), "out_geo": (34.4, 135.2)},
            {"in": "도쿄(NRT)", "out": "상하이(PVG)", "price": 400000, "peak": 700000, "in_geo": (35.7, 140.3), "out_geo": (31.1, 121.8)},
            {"in": "파리(CDG)", "out": "런던(LHR)", "price": 1100000, "peak": 1900000, "in_geo": (49.0, 2.5), "out_geo": (51.4, -0.4)},
        ]
        
        final_list = []
        for d in mock_data:
            # 1. 거리 계산
            dist = geodesic(d['in_geo'], d['out_geo']).km
            # 2. 할인율 계산
            discount = (d['peak'] - d['price']) / d['peak']
            
            is_valid = True
            note = "조건 충족"
            
            if dist > 600:
                is_valid = False
                note = f"이동불가 (거리 {int(dist)}km)"
            elif discount < 0.3:
                is_valid = False
                note = "할인율 미달"
            elif not (budget[0] <= d['price'] <= budget[1]):
                is_valid = False
                note = "예산 초과/미달"

            final_list.append({
                "도시(IN)": d['in'], "도시(OUT)": d['out'],
                "실제 가격": d['price'], "할인율": f"{int(discount*100)}%",
                "상태": "✅ 추천" if is_valid else "❌ 제외",
                "이유": note
            })

        df = pd.DataFrame(final_list)

        # 판다스 버전 호환성 스타일링
        def style_status(val):
            color = 'green' if '✅' in str(val) else 'red'
            return f'color: {color}; font-weight: bold'

        styler = df.style.format({"실제 가격": "{:,}원"})
        
        # hasattr를 사용하여 map/applymap 버전 갈등 해결
        if hasattr(styler, 'map'):
            styled_df = styler.map(style_status, subset=['상태'])
        else:
            styled_df = styler.applymap(style_status, subset=['상태'])

        st.table(styled_df)
        st.success("분석이 완료되었습니다!")