import streamlit as st
import pandas as pd
import datetime

# 1. 웹페이지 기본 설정 (에러 방지를 위해 가볍게 세팅)
st.set_page_config(page_title="폴리스가드 인 광주", page_icon="🚨", layout="wide")

st.title("🚨 우리동네 안전지킴이 '폴리스가드 (광주 ver.)'")
st.markdown("광주 시민들이 제보한 데이터를 기반으로 **광주경찰청**과 **구청**이 협력하는 스마트 예방치안 플랫폼입니다.")

# 2. 광주 5개 자치구별 정확한 위도(lat) / 경도(lon) 좌표 설정
GU_COORD = {
    "동구 (충장로 부근)": {"lat": 35.1472, "lon": 126.9192},
    "서구 (상무지구 부근)": {"lat": 35.1517, "lon": 126.8525},
    "남구 (봉선동 부근)": {"lat": 35.1325, "lon": 126.8925},
    "북구 (전남대 후문 부근)": {"lat": 35.1765, "lon": 126.9080},
    "광산구 (첨단지구 부근)": {"lat": 35.1900, "lon": 126.8000}
}

# 3. 데이터 저장소 초기화 (초기 예시 데이터 3개)
if 'db' not in st.session_state:
    st.session_state.db = [
        {"구역": "동구 (충장로 부근)", "lat": 35.1472, "lon": 126.9192, "유형": "CCTV 사각지대 및 가로등 고장", "내용": "골목길이 저녁 시간에 너무 어둡습니다.", "기관": "동구청 (시설 개선)"},
        {"구역": "서구 (상무지구 부근)", "lat": 35.1517, "lon": 126.8525, "유형": "우범지역 정황 (비행 등)", "내용": "공원 근처에 심야 시간 순찰이 필요합니다.", "기관": "서부경찰서 (순찰 강화)"},
        {"구역": "북구 (전남대 후문 부근)", "lat": 35.1765, "lon": 126.9080, "유형": "CCTV 사각지대 및 가로등 고장", "내용": "원룸촌 골목에 CCTV가 부족합니다.", "기관": "북구청 (시설 개선)"}
    ]

# 화면 좌우 1:1 분할
col1, col2 = st.columns([1, 1])

# 4. [왼쪽 화면] 시민들이 쉽게 입력하는 제보창
with col1:
    st.subheader("📍 광주 위험지역 제보하기")
    
    with st.form(key='report_form', clear_on_submit=True):
        location = st.selectbox("제보할 광주 자치구 선택", list(GU_COORD.keys()))
        category = st.selectbox("위험 유형 선택", ["CCTV 사각지대 및 가로등 고장", "우범지역 정황 (비행 등)", "기타 예방치안 요청"])
        details = st.text_area("상세 내용", placeholder="상황을 간단히 적어주세요.")
        
        # 행정 자동 분류 로직 (구청 vs 경찰서)
        if category == "CCTV 사각지대 및 가로등 고장":
            dept = f"{location.split()[0]}청 (시설 개선)"
        else:
            if "동구" in location: dept = "동부경찰서 (순찰 강화)"
            elif "서구" in location: dept = "서부경찰서 (순찰 강화)"
            elif "남구" in location: dept = "남부경찰서 (순찰 강화)"
            elif "북구" in location: dept = "북부경찰서 (순찰 강화)"
            else: dept = "광산경찰서 (순찰 강화)"
            
        submit_button = st.form_submit_button(label="제보 등록하기")
        
        if submit_button and details:
            # 새로운 제보 데이터를 리스트에 추가
            new_data = {
                "구역": location,
                "lat": GU_COORD[location]["lat"],
                "lon": GU_COORD[location]["lon"],
                "유형": category,
                "내용": details,
                "기관": dept
            }
            st.session_state.db.append(new_data)
            st.success("🚨 제보가 접수되어 관할 기관으로 이관되었습니다!")

# 5. [오른쪽 화면] 로딩 에러 해결된 광주 지도
with col2:
    st.subheader("🗺️ 광주 예방치안 실시간 지도")
    
    # [핵심 변경] 전체 데이터에서 오직 지도 전용 좌표(lat, lon)만 쏙 뽑아서 데이터프레임을 만듭니다.
    # 이렇게 해야 스트림릿 내장 지도가 렉 걸리지 않고 즉시 로딩됩니다.
    coords_only = pd.DataFrame([{"lat": x["lat"], "lon": x["lon"]} for x in st.session_state.db])
    
    # 붉은 점 크기를 60으로 키워 가시성을 높였습니다.
    st.map(coords_only, size=60)

# 6. [하단 화면] 경찰관/공무원용 통합 데이터 대시보드 (텍스트 전용 표)
st.markdown("---")
st.subheader("📋 광주 치안 행정 통합 데이터 현황")

# 보기 좋게 표 형태로 변환
table_df = pd.DataFrame([
    {"제보구역": x["구역"], "위험유형": x["유형"], "상세내용": x["내용"], "관할기관": x["기관"]} 
    for x in st.session_state.db
])

st.dataframe(table_df, use_container_width=True)
