"""
이미지 생성 서비스: Stable Diffusion + ControlNet를 사용한 조건부 이미지 변환
GPU 메모리 최적화 지원
"""
import torch
import numpy as np
from PIL import Image
from io import BytesIO
import base64
from typing import Optional, Tuple
from pathlib import Path
import logging
from gpu_optimization import apply_gpu_optimizations, GPUOptimizationConfig

logger = logging.getLogger(__name__)

class ImageGenerationService:
    def __init__(self, model_id: str = "stabilityai/stable-diffusion-2-1", 
                 use_controlnet: bool = True,
                 device: str = "cuda" if torch.cuda.is_available() else "cpu",
                 gpu_profile: str = "auto"):
        """
        이미지 생성 서비스 초기화
        
        Args:
            model_id: HuggingFace 모델 ID
            use_controlnet: ControlNet 사용 여부
            device: 실행 디바이스 (cuda/cpu)
            gpu_profile: GPU 최적화 프로필 (minimal, balanced, normal, aggressive, cpu, auto)
        """
        self.model_id = model_id
        self.device = device
        self.use_controlnet = use_controlnet
        self.gpu_profile = gpu_profile
        self.pipe = None
        self.controlnet = None
        
        # GPU 설정 출력
        gpu_config = GPUOptimizationConfig.get_config_summary()
        logger.info(f"GPU Configuration: {gpu_config['device_name']}")
        logger.info(f"Initializing ImageGenerationService on {device}")
        
        self._initialize_pipeline()
    
    def _initialize_pipeline(self):
        """Stable Diffusion 파이프라인 초기화 (GPU 최적화 포함)"""
        try:
            from diffusers import StableDiffusionPipeline
            
            logger.info(f"Loading model: {self.model_id}")
            
            # 프로필에 따른 dtype 결정
            profile_name, profile_config = GPUOptimizationConfig.detect_profile() if self.gpu_profile == "auto" else (self.gpu_profile, GPUOptimizationConfig.OPTIMIZATION_PROFILES[self.gpu_profile])
            
            dtype = torch.float16 if profile_config["dtype"] == torch.float16 else torch.float32
            
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_id,
                torch_dtype=dtype,
                safety_checker=None  # 오픈소스 안전성 체커만 사용
            ).to(self.device)
            
            # GPU 최적화 적용
            logger.info(f"Applying GPU optimizations: {profile_name}")
            apply_gpu_optimizations(self.pipe, self.gpu_profile)
            
            logger.info(f"Pipeline initialized successfully using {profile_name} profile")
            
        except Exception as e:
            logger.error(f"Failed to initialize pipeline: {e}")
            raise
    
    def transform_image(self, 
                       input_image: Image.Image,
                       prompt: str,
                       strength: float = 0.75,
                       guidance_scale: float = 7.5,
                       num_inference_steps: int = 50,
                       seed: Optional[int] = None) -> Image.Image:
        """
        입력 이미지를 프롬프트에 따라 변환
        
        Args:
            input_image: PIL 이미지 객체
            prompt: 변환 지시 프롬프트
            strength: 변환 강도 (0.0-1.0), 높을수록 원본과의 차이 커짐
            guidance_scale: 프롬프트 추종 강도 (7.5가 권장)
            num_inference_steps: 디노이징 스텝 수
            seed: 재현성을 위한 시드값
        
        Returns:
            변환된 PIL 이미지
        """
        
        if self.pipe is None:
            raise RuntimeError("Pipeline not initialized")
        
        # 입력 이미지 전처리
        input_image = self._preprocess_image(input_image)
        
        try:
            if seed is not None:
                torch.manual_seed(seed)
            
            logger.info(f"Generating image with prompt: {prompt[:50]}...")
            
            # img2img 파이프라인 사용 (원본 이미지 기반 변환)
            from diffusers import StableDiffusionImg2ImgPipeline
            
            img2img_pipe = StableDiffusionImg2ImgPipeline.from_components(
                vae=self.pipe.vae,
                text_encoder=self.pipe.text_encoder,
                tokenizer=self.pipe.tokenizer,
                unet=self.pipe.unet,
                scheduler=self.pipe.scheduler,
                safety_checker=None,
                feature_extractor=None
            ).to(self.device)
            
            output = img2img_pipe(
                prompt=prompt,
                image=input_image,
                strength=strength,
                guidance_scale=guidance_scale,
                num_inference_steps=num_inference_steps,
                generator=torch.Generator(device=self.device).manual_seed(seed) if seed else None
            ).images[0]
            
            logger.info("Image generation completed")
            return output
            
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            raise
    
    def _preprocess_image(self, image: Image.Image, size: Tuple[int, int] = (512, 512)) -> Image.Image:
        """
        입력 이미지 전처리
        - 크기 조정
        - 정규화
        """
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        image = image.resize(size, Image.Resampling.LANCZOS)
        return image
    
    @staticmethod
    def image_to_base64(image: Image.Image) -> str:
        """PIL 이미지를 Base64 문자열로 변환"""
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return img_str
    
    @staticmethod
    def base64_to_image(img_str: str) -> Image.Image:
        """Base64 문자열을 PIL 이미지로 변환"""
        img_data = base64.b64decode(img_str)
        return Image.open(BytesIO(img_data))


class ControlNetService:
    """ControlNet을 사용한 고급 이미지 변환 (추후 구현)"""
    
    def __init__(self, controlnet_model_id: str = "lllyasviel/sd-controlnet-canny"):
        self.controlnet_model_id = controlnet_model_id
        self.controlnet = None
    
    def extract_edge_map(self, image: Image.Image) -> Image.Image:
        """Canny edge detection으로 엣지 맵 추출"""
        import cv2
        
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        edges = cv2.Canny(img_cv, 100, 200)
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        
        return Image.fromarray(cv2.cvtColor(edges, cv2.COLOR_BGR2RGB))
    
    def transform_with_controlnet(self, 
                                  image: Image.Image,
                                  edge_map: Image.Image,
                                  prompt: str) -> Image.Image:
        """ControlNet을 사용한 변환 (추후 연동)"""
        # TODO: ControlNetPipeline 연동
        return image
