import requests

def get_drug_ingredients(item_name, api_key):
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
        if items:
            return items[0].get("ITEM_INGR_NAME", "성분 정보 없음")
        return None
    except:
        return "API 연결 오류"

# --- 메인 프로그램 ---
api_key = "b9aee03c1baac53d294ac6aa77882f173815ef37b7be9f464804bb56a297137c"

print("=== 의약품 안전 알리미 ===")
age = int(input("나이를 입력하세요: "))

# [기능 추가 1] 임신 여부 입력 검증 (y/n 이외 입력 시 무한 루프)
while True:
    is_pregnant_input = input("임신 중이십니까? (y/n): ").lower()
    if is_pregnant_input in ['y', 'n']:
        is_pregnant = (is_pregnant_input == 'y')
        break
    else:
        print("⚠️ 잘못된 입력입니다. 'y' 또는 'n'으로만 대답해 주세요.")

symptoms = input("현재 증상을 입력하세요: ")
my_drugs_input = input("복용 중인 약 이름을 입력하세요 (쉼표로 구분): ")
my_drugs = [d.strip() for d in my_drugs_input.split(',')]
food = input("최근 섭취한 음식/음료를 입력하세요: ")

print("\n--- 분석 결과 ---")

# 1. 고위험군 체크
if age < 12 or age > 65 or is_pregnant:
    print("[경고] 고위험군(어린이/노약자/임산부)입니다. 복용 전 반드시 전문가와 상의하세요.")

# [기능 추가 2] 성분 분석 및 중복 복용 체크
ingredient_dict = {} # {성분명: [약이름1, 약이름2]} 형태로 저장

for drug in my_drugs:
    ing = get_drug_ingredients(drug, api_key)
    if ing and ing != "API 연결 오류":
        print(f"[{drug}] 주요성분: {ing}")
        # 중복 체크를 위해 딕셔너리에 성분과 약 이름 저장
        if ing not in ingredient_dict:
            ingredient_dict[ing] = []
        ingredient_dict[ing].append(drug)
    else:
        print(f"[{drug}] 정보를 찾을 수 없습니다.")

print("\n--- ⚠️ 성분 중복 복용 확인 ---")
duplicate_found = False
for ing, drugs in ingredient_dict.items():
    if len(drugs) > 1:
        print(f"[위험] '{ing}' 성분이 중복됩니다! ({', '.join(drugs)})")
        print("      같은 성분을 여러 약으로 복용하면 과다복용의 위험이 있습니다.")
        duplicate_found = True

if not duplicate_found:
    print("확인된 성분 중복이 없습니다.")

# 3. 음식 상호작용 (예시)
if "술" in food or "알코올" in food:
    for ing in ingredient_dict.keys():
        if "Acetaminophen" in ing:
            print("[절대 금지] 아세트아미노펜 복용 중 음주는 간 부전을 일으킬 수 있습니다!")

print("\n* 결과는 참고용이며, 정확한 사항은 약사/의사에게 문의하세요.")
