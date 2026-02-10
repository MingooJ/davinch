"""
Streamlit 프론트엔드: NuScenes 이미지 변환 UI
"""
import streamlit as st
import requests
import json
from PIL import Image
import io
import pandas as pd
from datetime import datetime
import time

# Streamlit 페이지 설정
st.set_page_config(
    page_title="NuScenes Image Transformer",
    page_icon="🚗",
    layout="wide"
)

# 스타일 설정
st.markdown("""
    <style>
    .header {
        font-size: 2.5em;
        font-weight: bold;
        color: #1f77b4;
    }
    .subheader {
        font-size: 1.5em;
        font-weight: bold;
        color: #333;
    }
    </style>
    """, unsafe_allow_html=True)

# API 기본 URL
API_URL = "http://localhost:8000"

def check_health():
    """API 헬스 체크"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def upload_image(uploaded_file):
    """이미지 업로드"""
    files = {"file": uploaded_file}
    response = requests.post(f"{API_URL}/api/upload-image", files=files)
    return response.json()

def generate_transformation(image_id, source_condition, target_condition, 
                           scene_context=None, strength=0.75, steps=50, seed=None):
    """이미지 변환 요청"""
    payload = {
        "source_condition": source_condition,
        "target_condition": target_condition,
        "scene_context": scene_context,
        "strength": strength,
        "num_inference_steps": steps,
        "seed": seed
    }
    
    response = requests.post(
        f"{API_URL}/api/generate-transformation",
        params={"image_id": image_id},
        json=payload
    )
    return response.json()

def get_transformations(limit=10):
    """변환 이력 조회"""
    response = requests.get(f"{API_URL}/api/transformations", params={"limit": limit})
    return response.json()

def get_config():
    """설정 조회"""
    response = requests.get(f"{API_URL}/api/config")
    return response.json()

# ============ 메인 UI ============

st.markdown('<div class="header">🚗 NuScenes Image Transformer</div>', unsafe_allow_html=True)
st.markdown("**자율주행 데이터셋 이미지 변환 도구 (LLM + RAG + Stable Diffusion)**")
st.markdown("---")

# 헬스 체크
if not check_health():
    st.error("⚠️ API 서버에 연결할 수 없습니다. 백엔드를 먼저 시작하세요: `python backend/main.py`")
    st.stop()

st.success("✅ API 서버 연결됨")

# 설정 표시
try:
    config = get_config()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("LLM 모델", config.get("llm_model", "N/A"))
    with col2:
        st.metric("이미지 생성 모델", config.get("image_generation_model", "N/A")[:40])
    with col3:
        st.metric("디바이스", config.get("device", "N/A"))
except Exception as e:
    st.warning(f"설정 로드 실패: {e}")

st.markdown("---")

# ============ 탭 레이아웃 ============
tab1, tab2, tab3 = st.tabs(["🎨 이미지 변환", "📊 변환 이력", "ℹ️ 도움말"])

# ============ 탭 1: 이미지 변환 ============
with tab1:
    st.markdown('<div class="subheader">1️⃣ 단계: 이미지 업로드</div>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "nuscenes 이미지 선택 (PNG, JPG)",
        type=["png", "jpg", "jpeg"],
        key="image_uploader"
    )
    
    image_id = None
    if uploaded_file:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**원본 이미지**")
            image = Image.open(uploaded_file)
            st.image(image, use_column_width=True)
            
            # 이미지 정보
            st.caption(f"크기: {image.size} | 형식: {image.format}")
        
        with col2:
            st.markdown("**업로드 중...**")
            with st.spinner("이미지 업로드 중..."):
                try:
                    result = upload_image(uploaded_file)
                    image_id = result.get("image_id")
                    st.success(f"✅ 업로드 완료 (ID: {image_id})")
                    
                    # 업로드 정보 표시
                    st.json({
                        "image_id": image_id,
                        "filename": result.get("filename"),
                        "size": result.get("size"),
                        "uploaded_at": result.get("uploaded_at")
                    })
                except Exception as e:
                    st.error(f"업로드 실패: {e}")
                    image_id = None
    
    if image_id:
        st.markdown("---")
        st.markdown('<div class="subheader">2️⃣ 단계: 변환 조건 설정</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            source_condition = st.selectbox(
                "원본 조건",
                [
                    "맑은 날씨, 낮 12시",
                    "맑은 날씨, 저녁 17시",
                    "구름이 많은 낮",
                    "야간, 맑음",
                ]
            )
        
        with col2:
            target_condition = st.selectbox(
                "목표 조건",
                [
                    "비 오는 저녁, 18시",
                    "빈 밤, 도시 조명",
                    "안개낀 아침",
                    "눈이 오는 오후",
                    "황금시간 일몰",
                ]
            )
        
        scene_context = st.text_input(
            "장면 추가 정보 (선택)",
            placeholder="예: 고속도로, 3차선, 고가도로"
        )
        
        st.markdown("**고급 설정**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            strength = st.slider(
                "변환 강도",
                min_value=0.3,
                max_value=1.0,
                value=0.75,
                step=0.05,
                help="높을수록 원본 이미지에서 더 많이 변함"
            )
        
        with col2:
            num_steps = st.slider(
                "생성 스텝 수",
                min_value=20,
                max_value=100,
                value=50,
                step=10,
                help="높을수록 화질이 좋지만 시간이 오래 걸림"
            )
        
        with col3:
            seed_input = st.text_input(
                "시드값 (선택)",
                placeholder="일관된 결과를 위해 입력"
            )
            seed = int(seed_input) if seed_input and seed_input.isdigit() else None
        
        st.markdown("---")
        st.markdown('<div class="subheader">3️⃣ 단계: 변환 실행</div>', unsafe_allow_html=True)
        
        if st.button("🚀 이미지 변환 시작", use_container_width=True):
            with st.spinner("변환 중입니다... (1-5분 소요)"):
                try:
                    result = generate_transformation(
                        image_id=image_id,
                        source_condition=source_condition,
                        target_condition=target_condition,
                        scene_context=scene_context if scene_context else None,
                        strength=strength,
                        steps=num_steps,
                        seed=seed
                    )
                    
                    if result.get("status") == "completed":
                        st.success("✅ 변환 완료!")
                        
                        # 결과 표시
                        task_id = result.get("task_id")
                        generated_prompt = result.get("generated_prompt")
                        output_url = result.get("output_image_url")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**생성된 프롬프트**")
                            st.info(generated_prompt)
                        
                        with col2:
                            st.markdown("**메타데이터**")
                            metadata = result.get("metadata", {})
                            st.json({
                                "task_id": task_id,
                                "source": source_condition,
                                "target": target_condition,
                                "timestamp": metadata.get("timestamp")
                            })
                        
                        if output_url:
                            st.markdown("---")
                            st.markdown("**변환 결과**")
                            try:
                                img_response = requests.get(f"{API_URL}{output_url}")
                                output_image = Image.open(io.BytesIO(img_response.content))
                                st.image(output_image, use_column_width=True)
                                
                                # 다운로드 버튼
                                img_bytes = io.BytesIO()
                                output_image.save(img_bytes, format="PNG")
                                img_bytes.seek(0)
                                
                                st.download_button(
                                    label="📥 이미지 다운로드",
                                    data=img_bytes,
                                    file_name=f"transformed_{task_id}.png",
                                    mime="image/png",
                                    use_container_width=True
                                )
                            except:
                                st.warning("변환된 이미지를 불러올 수 없습니다.")
                    else:
                        st.error(f"변환 실패: {result.get('message')}")
                        st.json(result)
                
                except Exception as e:
                    st.error(f"오류 발생: {e}")

# ============ 탭 2: 변환 이력 ============
with tab2:
    st.markdown("**최근 변환 이력**")
    
    try:
        with st.spinner("변환 이력 로드 중..."):
            history = get_transformations(limit=20)
        
        results = history.get("results", [])
        
        if results:
            # 테이블 형식으로 표시
            table_data = []
            for item in results:
                table_data.append({
                    "Task ID": item.get("task_id", "N/A")[:8],
                    "원본 조건": item.get("source_condition", "N/A"),
                    "목표 조건": item.get("target_condition", "N/A"),
                    "시간": item.get("timestamp", "N/A")[-8:]  # 시간만 표시
                })
            
            df = pd.DataFrame(table_data)
            st.dataframe(df, use_container_width=True)
            
            st.markdown(f"**총 {history.get('total', 0)}개의 변환 기록**")
        else:
            st.info("변환 이력이 없습니다.")
    
    except Exception as e:
        st.error(f"이력 로드 실패: {e}")

# ============ 탭 3: 도움말 ============
with tab3:
    st.markdown("### 사용 방법")
    
    st.markdown("""
    1. **이미지 업로드**: nuscenes 데이터셋의 카메라 이미지 선택
    2. **변환 조건 설정**: 원본과 목표 조건 선택
    3. **고급 설정 (선택)**: 변환 강도, 스텝 수 등 조정
    4. **변환 실행**: "이미지 변환 시작" 버튼 클릭
    5. **결과 확인 및 다운로드**: 변환된 이미지 확인 및 저장
    
    ### 기술 스택
    
    - **LLM**: Ollama + Mistral (로컬 실행)
    - **이미지 생성**: Stable Diffusion 2.1
    - **벡터 DB**: Qdrant (RAG 저장소)
    - **백엔드**: FastAPI
    - **프론트**: Streamlit
    
    ### 시스템 요구사항
    
    - GPU: VRAM 8GB 이상 권장 (NVIDIA CUDA)
    - CPU 모드: 가능하지만 매우 느림 (10+ 분)
    - RAM: 16GB 이상 권장
    
    ### 변환 조건 가이드
    
    | 조건 | 설명 |
    |------|------|
    | 맑은 날씨, 낮 | 높은 명도, 선명한 그림자, 일반적인 도로 |
    | 비 오는 저녁 | 젖은 도로, 스프레이, 어두운 조명 |
    | 야간 | 낮은 명도, 가로등, 차량 헤드라이트 |
    | 안개 | 시야 감소, 흐릿한 배경, 회색 톤 |
    | 눈 | 흰색 도로, 낮은 대비, 추운 톤 |
    
    ### 주의사항
    
    ⚠️ **첫 실행은 모델 다운로드로 시간이 걸립니다** (5-10분)
    - Stable Diffusion 2.1 모델 (~5GB)
    - sentence-transformers 임베딩 모델 (~500MB)
    
    🔧 **GPU 메모리 부족 시**:
    - 웹 UI에서 "변환 강도"를 낮추기
    - "생성 스텝 수"를 줄이기 (20-30)
    - 더 작은 모델로 변경 (requirements.txt 수정 후 재시작)
    """)
    
    st.markdown("---")
    st.markdown("**연락처**: [GitHub Issues](https://github.com/)")
