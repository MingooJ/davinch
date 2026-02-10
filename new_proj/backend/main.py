"""
FastAPI 메인 서버: Autonomous Driving Image Transformation Pipeline
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from PIL import Image
import io
import uuid
import logging
from datetime import datetime
from typing import Optional, List
from pathlib import Path
import json
import os

from llm_service import LLMService, RAGService
from image_service import ImageGenerationService
from gpu_optimization import GPUOptimizationConfig

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI 앱 초기화
app = FastAPI(
    title="NuScenes Image Transformation API",
    description="자율주행 데이터셋 이미지 변환 (LLM + RAG + Stable Diffusion)",
    version="0.1.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 서비스 초기화
llm_service = None
rag_service = None
image_service = None

# 저장 디렉토리
UPLOAD_DIR = Path("./data/uploads")
OUTPUT_DIR = Path("./data/outputs")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 변환 요청 스키마
class TransformationRequest(BaseModel):
    source_condition: str  # 예: "맑은 날씨, 낮 12시"
    target_condition: str  # 예: "비 오는 저녁, 18시"
    scene_context: Optional[str] = None  # 예: "고속도로, 3차선"
    strength: float = 0.75
    num_inference_steps: int = 50
    seed: Optional[int] = None

class TransformationResponse(BaseModel):
    task_id: str
    status: str
    message: str
    generated_prompt: Optional[str] = None
    output_image_url: Optional[str] = None
    metadata: dict


@app.on_event("startup")
async def startup():
    """앱 시작 시 서비스 초기화"""
    global llm_service, rag_service, image_service
    
    logger.info("Initializing services...")
    
    # GPU 설정 출력
    gpu_config = GPUOptimizationConfig.get_config_summary()
    logger.info(f"GPU Configuration: {gpu_config['device_name']}")
    logger.info(f"Detected Profile: {gpu_config['detected_profile']}")
    
    try:
        llm_service = LLMService(model="mistral")
        rag_service = RAGService()
        
        # GPU 프로필 환경변수 확인
        gpu_profile = os.getenv("GPU_PROFILE", "auto")
        logger.info(f"GPU Profile: {gpu_profile}")
        
        image_service = ImageGenerationService(device="cuda", gpu_profile=gpu_profile)
        
        logger.info("All services initialized successfully")
    except Exception as e:
        logger.error(f"Startup error: {e}")
        # 이미지 생성 서비스 오류는 경고만 (LLM, RAG는 필수)
        if "ImageGenerationService" not in str(e):
            raise


@app.get("/health")
async def health_check():
    """헬스 체크 엔드포인트"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "llm": "ready" if llm_service else "not_ready",
            "rag": "ready" if rag_service else "not_ready",
            "image_generation": "ready" if image_service else "not_ready"
        }
    }


@app.post("/api/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """
    nuscenes 이미지 업로드
    
    Returns:
        이미지 ID 및 메타데이터
    """
    try:
        # 이미지 읽기
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # 유효성 검사
        if image.mode not in ["RGB", "RGBA"]:
            image = image.convert("RGB")
        
        # 파일 저장
        image_id = str(uuid.uuid4())[:8]
        file_path = UPLOAD_DIR / f"{image_id}.png"
        image.save(file_path)
        
        logger.info(f"Image uploaded: {image_id}, size: {image.size}")
        
        return {
            "image_id": image_id,
            "filename": file.filename,
            "size": image.size,
            "format": image.format,
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/generate-transformation")
async def generate_transformation(
    image_id: str,
    request: TransformationRequest,
    background_tasks: BackgroundTasks
):
    """
    이미지 변환 파이프라인 실행
    
    1. LLM으로 상세 프롬프트 생성
    2. RAG에서 유사 사례 검색
    3. Stable Diffusion으로 이미지 변환
    4. 결과 저장 및 메타데이터 기록
    """
    
    task_id = str(uuid.uuid4())[:8]
    
    try:
        # 업로드된 이미지 로드
        input_image_path = UPLOAD_DIR / f"{image_id}.png"
        if not input_image_path.exists():
            raise HTTPException(status_code=404, detail=f"Image {image_id} not found")
        
        input_image = Image.open(input_image_path)
        logger.info(f"Task {task_id}: Starting transformation")
        
        # 1. LLM 프롬프트 생성
        logger.info(f"Task {task_id}: Generating prompt via LLM...")
        generated_prompt = llm_service.generate_transformation_prompt(
            source_condition=request.source_condition,
            target_condition=request.target_condition,
            scene_context=request.scene_context
        )
        
        logger.info(f"Task {task_id}: Generated prompt: {generated_prompt[:100]}...")
        
        # 2. RAG 유사 사례 검색
        logger.info(f"Task {task_id}: Searching similar transformations...")
        similar = rag_service.retrieve_similar_transformations(
            request.source_condition,
            request.target_condition,
            top_k=3
        )
        
        # 3. 이미지 생성
        if image_service:
            logger.info(f"Task {task_id}: Generating image with Stable Diffusion...")
            output_image = image_service.transform_image(
                input_image=input_image,
                prompt=generated_prompt,
                strength=request.strength,
                num_inference_steps=request.num_inference_steps,
                seed=request.seed
            )
            
            # 결과 저장
            output_filename = f"{task_id}_output.png"
            output_path = OUTPUT_DIR / output_filename
            output_image.save(output_path)
            
            logger.info(f"Task {task_id}: Image saved to {output_path}")
            
            output_url = f"/api/outputs/{output_filename}"
        else:
            output_url = None
            logger.warning(f"Task {task_id}: Image generation service not available")
        
        # 4. RAG에 저장
        background_tasks.add_task(
            rag_service.store_transformation,
            request.source_condition,
            request.target_condition,
            generated_prompt,
            {
                "task_id": task_id,
                "image_id": image_id,
                "scene_context": request.scene_context,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # 5. 메타데이터 저장
        metadata = {
            "task_id": task_id,
            "image_id": image_id,
            "source_condition": request.source_condition,
            "target_condition": request.target_condition,
            "generated_prompt": generated_prompt,
            "strength": request.strength,
            "num_inference_steps": request.num_inference_steps,
            "timestamp": datetime.now().isoformat()
        }
        
        metadata_path = OUTPUT_DIR / f"{task_id}_metadata.json"
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Task {task_id}: Completed successfully")
        
        return TransformationResponse(
            task_id=task_id,
            status="completed",
            message="Image transformation completed successfully",
            generated_prompt=generated_prompt,
            output_image_url=output_url,
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Task {task_id}: Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/outputs/{filename}")
async def get_output_image(filename: str):
    """변환된 이미지 다운로드"""
    file_path = OUTPUT_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path, media_type="image/png")


@app.get("/api/transformations")
async def get_transformations(limit: int = 10, offset: int = 0):
    """
    최근 변환 이력 조회 (RAG 검색 결과)
    """
    try:
        # 로컬 파일시스템에서 메타데이터 읽기
        metadata_files = sorted(
            OUTPUT_DIR.glob("*_metadata.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        
        results = []
        for metadata_file in metadata_files[offset:offset+limit]:
            with open(metadata_file) as f:
                results.append(json.load(f))
        
        return {
            "total": len(metadata_files),
            "limit": limit,
            "offset": offset,
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error retrieving transformations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/config")
async def get_config():
    """현재 설정 조회"""
    gpu_config = GPUOptimizationConfig.get_config_summary()
    
    return {
        "llm_model": llm_service.model if llm_service else None,
        "image_generation_model": image_service.model_id if image_service else None,
        "device": str(image_service.device) if image_service else None,
        "gpu_profile": image_service.gpu_profile if image_service else None,
        "gpu_config": {
            "device_name": gpu_config['device_name'],
            "total_memory_gb": gpu_config['total_memory_gb'],
            "detected_profile": gpu_config['detected_profile'],
            "profile_description": gpu_config['profile_description']
        },
        "upload_dir": str(UPLOAD_DIR),
        "output_dir": str(OUTPUT_DIR)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
