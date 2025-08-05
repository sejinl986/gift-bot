import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
import re
from collections import Counter

# .env 파일 불러오기
load_dotenv()

# OpenAI 클라이언트 생성
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# 선물 데이터 저장/불러오기 함수
def load_gift_data():
    try:
        with open('gift_data.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_gift_data(data):
    with open('gift_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 선물 키워드 추출 함수
def extract_gifts(text):
    # 선물 관련 키워드들 (간단하게)
    gift_keywords = [
        '이어폰', '헤드폰', '텀블러', '보온병', '화장품', '향수', '의류', '옷', 
        '액세서리', '핸드폰', '케이스', '초콜릿', '디저트', '꽃', '화분',
        '책', '도서', '문구', '게임', '시계', '반지', '목걸이', '가방',
        '향초', '캔들', '커피', '차', '와인', '술', '스피커', '마우스',
        '키보드', '운동화', '신발', '모자', '지갑', '충전기', '보조배터리'
    ]
    
    found_gifts = []
    for keyword in gift_keywords:
        if keyword in text:
            found_gifts.append(keyword)
    return found_gifts

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
if "gift_data" not in st.session_state:
    st.session_state.gift_data = load_gift_data()

# 페이지 설정
st.set_page_config(page_title="🎁 선물 추천 챗봇", page_icon="🎁")

# 제목
st.title("🎁 선물 추천 챗봇")
st.write("어떤 선물을 찾고 계시나요? 자연스럽게 말씀해주세요!")

# 채팅 기록 저장
if "messages" not in st.session_state:
    st.session_state.messages = []

# 이전 대화 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력
if prompt := st.chat_input("예: 20대 여자친구 생일선물 추천해줘"):
    # 사용자 메시지 추가
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 응답 생성
    with st.chat_message("assistant"):
        # 시스템 프롬프트 (AI 역할 설정)
        system_prompt = """
        당신은 한국의 선물 추천 전문가입니다. 한국 사용자를 위해 맞춤형 선물을 추천해주세요.
        
        다음 정보를 자연스럽게 물어보고 선물을 추천하세요:
        1. 받는 사람의 나이대
        2. 성별
        3. 어떤 기념일인지 (생일, 명절, 결혼기념일 등)
        4. 받는 사람의 취향이나 관심사
        5. 예산 범위 (한국 원화로)
        
        정보가 충분하면 최소 3개 이상의 구체적인 선물을 추천하고, 
        각 선물의 이유와 가격대를 한국 원화(원)로 표시해주세요.
        
        한국에서 구매 가능한 제품들로 추천하고, 친근하고 도움이 되는 톤으로 대화하세요.
        """
        
        # OpenAI API 호출 (새 버전)
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    *st.session_state.messages
                ],
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            st.markdown(ai_response)
            
            # AI 응답을 기록에 추가
            st.session_state.messages.append({"role": "assistant", "content": ai_response})
            
            # AI 응답에서 선물 키워드 추출하여 저장
            gifts = extract_gifts(ai_response)
            if gifts:
                st.session_state.gift_data.extend(gifts)
                save_gift_data(st.session_state.gift_data)
            
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
            st.write("API 키가 올바른지 확인해주세요.")

# 사이드바에 실시간 인기 선물 TOP 10
with st.sidebar:
    st.header("🏆 실시간 인기 선물 TOP 10")
    
    # 선물 데이터가 있으면 TOP 10 표시
    if st.session_state.gift_data:
        gift_counts = Counter(st.session_state.gift_data)
        top_10 = gift_counts.most_common(10)
        
        for i, (gift, count) in enumerate(top_10, 1):
            st.write(f"{i}. {gift} ({count}회)")
    else:
        st.write("아직 추천된 선물이 없습니다.")
    
    st.divider()  # 구분선
    
    st.header("📋 사용법")
    st.write("""
    1. 채팅창에 자연스럽게 입력하세요
    
    **예시:**
    - "20대 남자친구 생일선물 추천해줘"
    - "어머니 생신선물 뭐가 좋을까요?"
    - "결혼기념일 선물 고민이에요"
    
    2. AI가 질문하면 답변해주세요
    
    3. 맞춤 선물 추천을 받으세요!
    """)
    
    st.header("⚙️ 설정")
    if st.button("대화 초기화"):
        st.session_state.messages = []
        st.rerun()
    
    if st.button("선물 데이터 초기화"):
        st.session_state.gift_data = []
        save_gift_data([])
        st.rerun()