"""
빠른 테스트 스크립트: nuscenes 이미지 샘플 다운로드 및 변환 테스트
"""
import requests
import json
from PIL import Image
import io
import time
from pathlib import Path

# 설정
API_URL = "http://localhost:8000"
SAMPLE_DIR = Path("./data/samples")
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

def check_api_health():
    """API 상태 확인"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        if response.status_code == 200:
            print("✅ API 서버 정상")
            return True
        else:
            print("❌ API 서버 응답 오류")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ API 서버에 연결할 수 없습니다.")
        print("   먼저 백엔드를 시작하세요: python backend/main.py")
        return False

def download_sample_image():
    """샘플 이미지 다운로드 (nuscenes mini에서)"""
    sample_path = SAMPLE_DIR / "sample.png"
    
    if sample_path.exists():
        print(f"✅ 샘플 이미지 이미 있음: {sample_path}")
        return sample_path
    
    print("📥 샘플 이미지 다운로드 중...")
    
    # nuscenes 로고 이미지를 간단한 테스트용으로 사용
    # 실제로는 nuscenes 데이터셋에서 직접 다운로드해야 함
    
    # 대체: 간단한 테스트 이미지 생성
    print("   (실제 nuscenes 이미지를 사용하려면 수동으로 업로드하세요)")
    
    # 테스트용 이미지 생성
    test_image = Image.new('RGB', (512, 512), color=(73, 109, 137))
    test_image.save(sample_path)
    
    print(f"✅ 테스트 이미지 생성: {sample_path}")
    return sample_path

def test_image_upload(image_path):
    """이미지 업로드 테스트"""
    print(f"\n📤 이미지 업로드 중: {image_path}")
    
    try:
        with open(image_path, "rb") as f:
            files = {"file": f}
            response = requests.post(f"{API_URL}/api/upload-image", files=files)
        
        result = response.json()
        image_id = result.get("image_id")
        
        print(f"✅ 업로드 성공")
        print(f"   Image ID: {image_id}")
        print(f"   크기: {result.get('size')}")
        
        return image_id
    
    except Exception as e:
        print(f"❌ 업로드 실패: {e}")
        return None

def test_transformation(image_id):
    """이미지 변환 테스트"""
    print(f"\n🎨 이미지 변환 시작 (ID: {image_id})")
    
    payload = {
        "source_condition": "맑은 날씨, 낮 12시",
        "target_condition": "비 오는 저녁, 18시",
        "scene_context": "고속도로",
        "strength": 0.75,
        "num_inference_steps": 30,  # 테스트용 낮은 스텝
        "seed": 42
    }
    
    try:
        response = requests.post(
            f"{API_URL}/api/generate-transformation",
            params={"image_id": image_id},
            json=payload
        )
        
        result = response.json()
        
        if result.get("status") == "completed":
            print(f"✅ 변환 완료")
            print(f"   Task ID: {result.get('task_id')}")
            print(f"   생성 프롬프트:")
            print(f"   {result.get('generated_prompt')}")
            
            output_url = result.get("output_image_url")
            if output_url:
                print(f"   출력 이미지: {output_url}")
            
            return result
        else:
            print(f"❌ 변환 실패")
            print(f"   메시지: {result.get('message')}")
            return None
    
    except Exception as e:
        print(f"❌ 요청 실패: {e}")
        return None

def test_get_transformations():
    """변환 이력 조회 테스트"""
    print(f"\n📊 변환 이력 조회")
    
    try:
        response = requests.get(
            f"{API_URL}/api/transformations",
            params={"limit": 5}
        )
        
        result = response.json()
        total = result.get("total", 0)
        results = result.get("results", [])
        
        print(f"✅ 조회 성공")
        print(f"   총 기록: {total}개")
        
        if results:
            print(f"   최근 {len(results)}개:")
            for item in results[:3]:
                print(f"   - {item.get('task_id')}: {item.get('source_condition')} → {item.get('target_condition')}")
        
        return result
    
    except Exception as e:
        print(f"❌ 조회 실패: {e}")
        return None

def main():
    """메인 테스트 함수"""
    print("=" * 60)
    print("🚗 NuScenes Image Transformer - 빠른 테스트")
    print("=" * 60)
    
    # 1. API 상태 확인
    if not check_api_health():
        return
    
    # 2. 설정 조회
    print("\n⚙️  설정 정보:")
    try:
        response = requests.get(f"{API_URL}/api/config")
        config = response.json()
        print(f"   LLM 모델: {config.get('llm_model')}")
        print(f"   이미지 생성 모델: {config.get('image_generation_model', 'Not available')[:50]}")
        print(f"   디바이스: {config.get('device')}")
    except:
        print("   ⚠️ 설정 정보를 불러올 수 없습니다")
    
    # 3. 샘플 이미지 준비
    sample_path = download_sample_image()
    
    # 4. 이미지 업로드
    image_id = test_image_upload(sample_path)
    if not image_id:
        return
    
    # 5. 이미지 변환
    print("\n⏳ 변환 진행 중... (1-5분 소요, GPU 환경에 따라 다름)")
    transformation = test_transformation(image_id)
    
    # 6. 이력 조회
    if transformation:
        time.sleep(2)  # 데이터베이스 저장 대기
        test_get_transformations()
    
    print("\n" + "=" * 60)
    print("✅ 테스트 완료!")
    print("=" * 60)
    print("\n다음 단계:")
    print("1. GUI 테스트: streamlit run frontend/app.py")
    print("2. API 테스트: curl http://localhost:8000/health")
    print("3. 이미지 변환: API 엔드포인트 참고")

if __name__ == "__main__":
    main()
