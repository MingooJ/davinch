"""
nuscenes 데이터셋 유틸리티
"""
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pickle
import logging

logger = logging.getLogger(__name__)

class NuscenesLoader:
    """NuScenes 데이터셋 로더"""
    
    def __init__(self, nuscenes_root: str = "./data/nuscenes"):
        self.root = Path(nuscenes_root)
        self.data_dir = self.root / "samples"
        self.meta_dir = self.root / "v1.0-mini"
        
    def load_nuscenes_info(self) -> Dict:
        """NuScenes 메타데이터 로드"""
        try:
            # 표준 nuscenes 구조
            scene_file = self.meta_dir / "scene.json"
            sample_file = self.meta_dir / "sample.json"
            
            with open(scene_file) as f:
                scenes = json.load(f)
            
            with open(sample_file) as f:
                samples = json.load(f)
            
            logger.info(f"NuScenes 메타데이터 로드: {len(scenes)} scenes, {len(samples)} samples")
            return {"scenes": scenes, "samples": samples}
        
        except FileNotFoundError:
            logger.warning("NuScenes 메타데이터를 찾을 수 없습니다.")
            return {}
    
    def get_sample_images(self, sample_token: str) -> Dict[str, Path]:
        """샘플의 모든 카메라 이미지 경로 반환"""
        cameras = [
            "CAM_FRONT",
            "CAM_FRONT_RIGHT", 
            "CAM_BACK_RIGHT",
            "CAM_BACK",
            "CAM_BACK_LEFT",
            "CAM_FRONT_LEFT"
        ]
        
        result = {}
        for camera in cameras:
            # 예: samples/CAM_FRONT/n015-2018-07-18-11-07-02-0400__CAM_FRONT__1531883530447416.jpg
            image_dir = self.data_dir / camera
            if image_dir.exists():
                images = list(image_dir.glob("*.jpg"))
                if images:
                    result[camera] = images[0]
        
        return result
    
    def list_samples(self, limit: int = 10) -> List[Tuple[str, Path]]:
        """사용 가능한 샘플 목록 반환"""
        samples = []
        
        # 카메라별 이미지 수집
        camera_dirs = list(self.data_dir.glob("CAM_*"))
        
        for camera_dir in camera_dirs:
            images = list(camera_dir.glob("*.jpg"))
            for image_path in images[:limit]:
                samples.append((image_path.stem, image_path))
        
        return samples[:limit]

class ConditionMapper:
    """조건 텍스트를 메타데이터로 매핑"""
    
    # 날씨 조건 매핑
    WEATHER_CONDITIONS = {
        "맑음": {"weather": "clear", "visibility": 100, "brightness": 0.8},
        "구름": {"weather": "cloudy", "visibility": 80, "brightness": 0.6},
        "비": {"weather": "rainy", "visibility": 40, "brightness": 0.3},
        "눈": {"weather": "snowy", "visibility": 30, "brightness": 0.4},
        "안개": {"weather": "foggy", "visibility": 20, "brightness": 0.5},
    }
    
    # 시간대 매핑
    DAYTIME_CONDITIONS = {
        "낮": {"hour": 12, "brightness": 0.8, "shadows": "strong"},
        "저녁": {"hour": 18, "brightness": 0.5, "shadows": "warm"},
        "야간": {"hour": 22, "brightness": 0.1, "shadows": "minimal"},
        "아침": {"hour": 6, "brightness": 0.6, "shadows": "soft"},
        "일몰": {"hour": 17, "brightness": 0.7, "shadows": "golden"},
    }
    
    # 도로 조건 매핑
    ROAD_CONDITIONS = {
        "고속도로": {"traffic": "light", "road_type": "highway", "lanes": 3},
        "시내": {"traffic": "heavy", "road_type": "urban", "lanes": 2},
        "지방도": {"traffic": "light", "road_type": "rural", "lanes": 1},
        "교차로": {"traffic": "medium", "road_type": "intersection", "lanes": 2},
    }
    
    @classmethod
    def parse_condition(cls, condition_text: str) -> Dict:
        """조건 텍스트 파싱"""
        metadata = {
            "weather": "unknown",
            "brightness": 0.5,
            "hour": 12,
            "road_type": "highway",
        }
        
        text_lower = condition_text.lower()
        
        # 날씨 조건 확인
        for weather_key, weather_meta in cls.WEATHER_CONDITIONS.items():
            if weather_key in text_lower:
                metadata.update(weather_meta)
        
        # 시간대 확인
        for time_key, time_meta in cls.DAYTIME_CONDITIONS.items():
            if time_key in text_lower:
                metadata.update(time_meta)
        
        # 도로 조건 확인
        for road_key, road_meta in cls.ROAD_CONDITIONS.items():
            if road_key in text_lower:
                metadata.update(road_meta)
        
        return metadata

class TransformationTemplate:
    """변환 템플릿 관리"""
    
    # 사전 정의된 변환 템플릿
    TEMPLATES = {
        "clear_to_rain": {
            "source": "맑은 날씨, 낮",
            "target": "비 오는 저녁",
            "prompt": "rainy evening, wet asphalt roads, water reflections, dark overcast sky, street lights reflection, spray from tires",
            "strength": 0.7,
            "description": "맑은 낮을 비 오는 저녁으로 변환"
        },
        "clear_to_night": {
            "source": "맑은 날씨, 낮",
            "target": "야간",
            "prompt": "dark night scene, street lights, car headlights, low visibility, dark sky, warm light reflections",
            "strength": 0.75,
            "description": "낮을 야간으로 변환"
        },
        "clear_to_snow": {
            "source": "맑은 날씨, 낮",
            "target": "눈",
            "prompt": "heavy snow, white roads, snowflakes in air, reduced visibility, overcast sky, cold white tones",
            "strength": 0.8,
            "description": "낮을 눈 오는 아침으로 변환"
        },
        "clear_to_fog": {
            "source": "맑은 날씨, 낮",
            "target": "안개",
            "prompt": "dense fog, visibility reduced to 30 meters, overcast sky, muted colors, low contrast, gray tones",
            "strength": 0.65,
            "description": "낮을 안개 낀 아침으로 변환"
        },
        "day_to_golden_hour": {
            "source": "낮",
            "target": "황금시간",
            "prompt": "golden hour sunset, warm orange lighting, long shadows, beautiful golden tones, low sun angle",
            "strength": 0.6,
            "description": "낮을 황금시간 일몰로 변환"
        }
    }
    
    @classmethod
    def get_template(cls, key: str) -> Optional[Dict]:
        """템플릿 조회"""
        return cls.TEMPLATES.get(key)
    
    @classmethod
    def list_templates(cls) -> List[str]:
        """템플릿 목록"""
        return list(cls.TEMPLATES.keys())
    
    @classmethod
    def suggest_template(cls, source: str, target: str) -> Optional[Dict]:
        """소스/타겟 기반 템플릿 추천"""
        for key, template in cls.TEMPLATES.items():
            if source.lower() in template["source"].lower() and target.lower() in template["target"].lower():
                return template
        
        return None
