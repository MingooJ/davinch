"""
LLM 서비스: Ollama를 통한 로컬 LLM 호출 및 프롬프트 생성
"""
import requests
import json
from typing import Optional, Dict, Any

class LLMService:
    def __init__(self, ollama_base_url: str = "http://localhost:11434", model: str = "mistral"):
        self.base_url = ollama_base_url
        self.model = model
        
    def generate_transformation_prompt(self, 
                                      source_condition: str,
                                      target_condition: str,
                                      scene_context: Optional[str] = None) -> str:
        """
        LLM을 사용해 이미지 변환용 상세 프롬프트 생성
        
        Args:
            source_condition: 원본 조건 (예: "맑은 날씨, 낮 12시")
            target_condition: 목표 조건 (예: "비 오는 저녁, 18시")
            scene_context: 장면 추가 정보 (예: "고속도로, 3차선")
        
        Returns:
            상세한 이미지 생성 프롬프트
        """
        
        system_prompt = """You are an expert in autonomous driving data augmentation and image generation prompting.
Your task is to generate a detailed, specific prompt for image transformation that will be used with Stable Diffusion and ControlNet.

The prompt should:
1. Describe weather/lighting changes precisely
2. Include road/environment details
3. Mention specific visual effects (wet roads, spray, reflections, etc.)
4. Specify lighting conditions quantitatively where possible
5. Exclude changes to vehicle structure or lane markings
6. Be under 100 words, technical and precise

Focus on photorealistic automotive dataset style."""

        user_input = f"""Transform autonomous driving scene:
FROM: {source_condition}
TO: {target_condition}
{f"Context: {scene_context}" if scene_context else ""}

Generate a detailed, technical prompt for Stable Diffusion ControlNet that transforms the image while maintaining scene geometry and structure."""

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": user_input,
                    "system": system_prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                print(f"LLM API Error: {response.status_code}")
                return self._default_prompt(target_condition)
                
        except requests.exceptions.ConnectionError:
            print("Warning: Ollama connection failed. Using fallback prompt.")
            return self._default_prompt(target_condition)
        except Exception as e:
            print(f"LLM Error: {e}")
            return self._default_prompt(target_condition)
    
    def _default_prompt(self, target_condition: str) -> str:
        """폴백용 기본 프롬프트"""
        prompts = {
            "rainy night": "rainy night, wet asphalt, street lights reflections, dark sky, raindrops on windows, spray from wheels, blurred background",
            "snowy day": "heavy snow, white roads, snowflakes in air, reduced visibility, overcast sky, cold lighting",
            "foggy morning": "dense fog, visibility 20 meters, overcast, muted colors, low contrast",
            "night": "dark night, street lights, car headlights, low visibility, shadows, warm lighting",
            "sunset": "golden hour lighting, long shadows, warm orange tones, clear sky, low sun angle",
            "sunny": "bright sunny day, clear sky, sharp shadows, high contrast, clear visibility"
        }
        
        for key, prompt in prompts.items():
            if key.lower() in target_condition.lower():
                return prompt
        
        return "professional autonomous driving scene, clear visibility, daytime, realistic automotive photography"


class RAGService:
    def __init__(self, qdrant_url: str = "http://localhost:6333"):
        self.qdrant_url = qdrant_url
        
    def store_transformation(self, 
                            source_condition: str,
                            target_condition: str,
                            generated_prompt: str,
                            metadata: Dict[str, Any] = None) -> bool:
        """
        변환 결과를 벡터 DB에 저장 (RAG 학습용)
        """
        # 추후 Qdrant 연동 시 구현
        print(f"Storing: {source_condition} -> {target_condition}")
        return True
    
    def retrieve_similar_transformations(self, 
                                        source_condition: str,
                                        target_condition: str,
                                        top_k: int = 3) -> list:
        """
        유사한 변환 사례 검색
        """
        # 추후 Qdrant 연동 시 구현
        return []
