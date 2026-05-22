import streamlit as st
import requests

# 1. 약물 정보를 가져오는 API 함수 (IDLE 버전과 동일)
def get_drug_info(item_name, api_key):
    url = "http://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService07/getDrugPrdtPrmsnInq07"
    params = {
        "serviceKey": api_key,
        "item_name": item_name,
        "type": "json",
        "numOfRows": 1
    }
    try:
        res = requests.get(url, params=params)
        data = res.json()
        items = data.get("body", {}).get("items", [])
        return items[0] if items else None
    except:
        return None

# --- 웹 화면 꾸미기 ---
st.set_page_config(page_title="의약품 안전 알리미", page_icon="💊")
st.title("💊 맞춤형 의약품 안전 알리미")
st.write("나이, 임신 여부, 복용 약물을 입력해 안전성을 체크하세요!")

# 2. 사용자 입력 섹션 (input() 대신 Streamlit 함수 사용)
col1, col2 = st.columns(2)

with col1:
    age = st.number_input("나이를 입력하세요", min_value=0, max_value=120, value=25)
    # y/n 질문 대신 선택 상자(Selectbox)를 사용합니다. 훨씬 편해요!
    is_pregnant = st.selectbox("임신 중이십니까?", ["아니오", "예"])

with col2:
    symptoms = st.text_input("현재 증상", placeholder="두통, 생리통 등")
    food = st.text_input("최근 먹은 음식/음료", placeholder="술, 커피 등")

# 복용 중인 약을 한 번에 입력받습니다.
drug_input = st.text_area("복용 중인 약 이름 (쉼표로 구분해서 적어주세요)", placeholder="타이레놀, 판콜에이")

# 3. 분석 시작 버튼
if st.button("🔍 안전성 분석 시작"):
    api_key = "b9aee03c1baac53d294ac6aa77882f173815ef37b7be9f464804bb56a297137c"
    
    if not drug_input:
        st.warning("분석할 약 이름을 입력해주세요!")
    else:
        my_drugs = [d.strip() for d in drug_input.split(',')]
        ing_map = {} # 성분 중복 체크용 딕셔너리
        
        st.subheader("📋 성분 분석 결과")
        
        # API 호출 및 성분 정리
        for d in my_drugs:
            info = get_drug_info(d, api_key)
            if info:
                ing = info.get('ITEM_INGR_NAME', '성분 정보 없음')
                st.write(f"✅ **{d}**: `{ing}`")
                
                # 중복 체크 로직
                if ing not in ing_map:
                    ing_map[ing] = []
                ing_map[ing].append(d)
            else:
                st.error(f"❌ **{d}**: 정보를 찾을 수 없습니다. (이름을 확인해 주세요)")

        st.divider()

        # 4. 종합 경고 알림
        st.subheader("⚠️ 주의 및 권고 사항")
        
        # 성분 중복 체크
        dup_found = False
        for ing, drugs in ing_map.items():
            if len(drugs) > 1:
                st.error(f"**[중복 복용 위험]** `{ing}` 성분이 '{', '.join(drugs)}'에 중복으로 들어있습니다! 한 번에 드시면 위험할 수 있습니다.")
                dup_found = True
        if not dup_found:
            st.info("성분 중복이 발견되지 않았습니다. 안심하셔도 좋습니다.")

        # 고위험군 알림
        if age < 12 or age > 65 or is_pregnant == "예":
            st.warning("🚨 **고위험군 안내:** 어린이, 노약자 또는 임산부는 약 복용 전 반드시 전문가와 상담해야 합니다.")

        # 음식 상호작용
        if "술" in food or "알코올" in food:
            for ing in ing_map.keys():
                if "Acetaminophen" in ing:
                    st.error("🚨 **음주 금지:** 현재 복용 중인 약에 '아세트아미노펜' 성분이 포함되어 있습니다. 술을 드시면 간 손상이 발생할 수 있습니다!")

st.caption("※ 본 데이터는 공공데이터포털 API를 활용하여 제작되었습니다.")
