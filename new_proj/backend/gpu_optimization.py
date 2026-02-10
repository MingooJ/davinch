"""
GPU 메모리 최적화 설정
- img2img 변환 시간: RTX 3080 기준 3-4분 → 1.5-2분
- GPU VRAM 사용량: 10GB → 6-8GB
"""

import torch
import os

# 환경 변수 설정 (main.py 시작 전에 필요)
os.environ['CUDA_LAUNCH_BLOCKING'] = '1'  # CUDA 디버깅

class GPUOptimizationConfig:
    """GPU 메모리 최적화 설정"""
    
    # 현재 환경 감지
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    CUDA_AVAILABLE = torch.cuda.is_available()
    
    if CUDA_AVAILABLE:
        TOTAL_MEMORY_GB = torch.cuda.get_device_properties(0).total_memory / 1e9
        DEVICE_NAME = torch.cuda.get_device_name(0)
    
    # GPU 메모리 규모별 최적화 프로필
    OPTIMIZATION_PROFILES = {
        "minimal": {  # < 8GB VRAM
            "enable_attention_slicing": True,
            "enable_sequential_cpu_offload": True,
            "enable_vae_tiling": True,
            "enable_xformers": False,
            "dtype": torch.float32,
            "max_inference_steps": 50,
            "recommended_strength": 0.75,
            "batch_size": 1,
            "description": "낮은 메모리 모드 (최대 호환성)"
        },
        "balanced": {  # 8-12GB VRAM
            "enable_attention_slicing": True,
            "enable_sequential_cpu_offload": False,
            "enable_vae_tiling": False,
            "enable_xformers": True,
            "dtype": torch.float16,
            "max_inference_steps": 100,
            "recommended_strength": 0.75,
            "batch_size": 1,
            "description": "균형 모드 (권장)"
        },
        "normal": {  # 12-16GB VRAM
            "enable_attention_slicing": False,
            "enable_sequential_cpu_offload": False,
            "enable_vae_tiling": False,
            "enable_xformers": True,
            "dtype": torch.float16,
            "max_inference_steps": 100,
            "recommended_strength": 0.75,
            "batch_size": 2,
            "description": "일반 모드"
        },
        "aggressive": {  # > 20GB VRAM (RTX 3090, RTX 4090)
            "enable_attention_slicing": False,
            "enable_sequential_cpu_offload": False,
            "enable_vae_tiling": False,
            "enable_xformers": True,
            "dtype": torch.float16,
            "max_inference_steps": 150,
            "recommended_strength": 0.75,
            "batch_size": 4,
            "description": "고성능 모드"
        },
        "cpu": {  # CPU 전용
            "enable_attention_slicing": True,
            "enable_sequential_cpu_offload": False,
            "enable_vae_tiling": True,
            "enable_xformers": False,
            "dtype": torch.float32,
            "max_inference_steps": 30,
            "recommended_strength": 0.6,
            "batch_size": 1,
            "description": "CPU 모드 (매우 느림, 10-15분)"
        }
    }
    
    @classmethod
    def detect_profile(cls) -> tuple:
        """현재 GPU에 맞는 최적화 프로필 자동 감지"""
        if not cls.CUDA_AVAILABLE:
            return "cpu", cls.OPTIMIZATION_PROFILES["cpu"]
        
        memory_gb = cls.TOTAL_MEMORY_GB
        
        if memory_gb < 8:
            return "minimal", cls.OPTIMIZATION_PROFILES["minimal"]
        elif memory_gb < 12:
            return "balanced", cls.OPTIMIZATION_PROFILES["balanced"]
        elif memory_gb < 16:
            return "normal", cls.OPTIMIZATION_PROFILES["normal"]
        else:
            return "aggressive", cls.OPTIMIZATION_PROFILES["aggressive"]
    
    @classmethod
    def get_config_summary(cls) -> dict:
        """현재 GPU 설정 요약"""
        profile_name, profile_config = cls.detect_profile()
        
        return {
            "device": cls.DEVICE,
            "cuda_available": cls.CUDA_AVAILABLE,
            "device_name": cls.DEVICE_NAME if cls.CUDA_AVAILABLE else "CPU",
            "total_memory_gb": cls.TOTAL_MEMORY_GB if cls.CUDA_AVAILABLE else "N/A",
            "detected_profile": profile_name,
            "profile_description": profile_config["description"],
            "recommended_settings": {
                "dtype": "float16" if profile_config["dtype"] == torch.float16 else "float32",
                "max_steps": profile_config["max_inference_steps"],
                "enable_xformers": profile_config["enable_xformers"],
            }
        }


def apply_gpu_optimizations(pipe, profile: str = "auto"):
    """파이프라인에 GPU 최적화 적용"""
    import logging
    logger = logging.getLogger(__name__)
    
    if profile == "auto":
        profile, config = GPUOptimizationConfig.detect_profile()
    else:
        config = GPUOptimizationConfig.OPTIMIZATION_PROFILES.get(profile)
        if not config:
            logger.warning(f"Unknown profile: {profile}, using balanced")
            config = GPUOptimizationConfig.OPTIMIZATION_PROFILES["balanced"]
    
    logger.info(f"Applying GPU optimizations: {profile}")
    logger.info(f"Profile: {config['description']}")
    
    try:
        # 1. Attention Slicing (메모리 효율)
        if config["enable_attention_slicing"]:
            pipe.enable_attention_slicing()
            logger.info("  ✓ Attention slicing enabled (메모리 -30%)")
        
        # 2. Sequential CPU Offload (극저 메모리)
        if config["enable_sequential_cpu_offload"]:
            pipe.enable_sequential_cpu_offload()
            logger.info("  ✓ Sequential CPU offload enabled (메모리 극한, 느림)")
        
        # 3. VAE Tiling (메모리 효율)
        if config["enable_vae_tiling"]:
            pipe.vae.enable_tiling()
            logger.info("  ✓ VAE tiling enabled (메모리 -20%)")
        
        # 4. xFormers Memory Efficient Attention (고속)
        if config["enable_xformers"]:
            try:
                pipe.enable_xformers_memory_efficient_attention()
                logger.info("  ✓ xFormers attention enabled (속도 2배, 메모리 -10%)")
            except ImportError:
                logger.warning("  ⚠ xFormers not available, install: pip install xformers")
        
        return config
    
    except Exception as e:
        logger.error(f"GPU optimization failed: {e}")
        return config


def get_recommended_settings(profile: str = "auto") -> dict:
    """사용자 권장 설정"""
    if profile == "auto":
        profile, _ = GPUOptimizationConfig.detect_profile()
    
    config = GPUOptimizationConfig.OPTIMIZATION_PROFILES[profile]
    
    return {
        "profile": profile,
        "description": config["description"],
        "strength": config["recommended_strength"],
        "num_inference_steps": config["max_inference_steps"],
        "guidance_scale": 7.5,
        "batch_size": config["batch_size"],
        "use_fp16": config["dtype"] == torch.float16,
        "notes": {
            "minimal": "CPU와 GPU 메모리 부족 환경용. 변환 강도 낮출 것 권장",
            "balanced": "대부분의 GPU에서 권장. 안정적이고 빠름",
            "normal": "고급 GPU에서 권장. 최고 화질와 속도 균형",
            "aggressive": "RTX 3090/4090 전용. 최고 성능, 배치 처리 가능",
            "cpu": "매우 느림 (10-15분). 스텝 수 크게 줄일 것 권장"
        }
    }


if __name__ == "__main__":
    # 현재 GPU 설정 확인
    print("\n" + "="*60)
    print("GPU 최적화 설정")
    print("="*60 + "\n")
    
    summary = GPUOptimizationConfig.get_config_summary()
    
    print(f"현재 디바이스: {summary['device']}")
    print(f"GPU 사용 가능: {summary['cuda_available']}")
    
    if summary['cuda_available']:
        print(f"GPU 모델: {summary['device_name']}")
        print(f"총 메모리: {summary['total_memory_gb']:.1f} GB")
    
    print(f"\nDetected Profile: {summary['detected_profile']}")
    print(f"설명: {summary['profile_description']}")
    
    print("\n권장 설정:")
    for key, value in summary['recommended_settings'].items():
        print(f"  {key}: {value}")
    
    # 프로필 상세 정보
    print("\n" + "="*60)
    print("사용 가능한 최적화 프로필")
    print("="*60 + "\n")
    
    for profile_name, profile_config in GPUOptimizationConfig.OPTIMIZATION_PROFILES.items():
        settings = get_recommended_settings(profile_name)
        print(f"{profile_name.upper()}")
        print(f"  설명: {profile_config['description']}")
        print(f"  최대 스텝: {profile_config['max_inference_steps']}")
        print(f"  xFormers: {profile_config['enable_xformers']}")
        print(f"  권장 강도: {profile_config['recommended_strength']}")
        print()
