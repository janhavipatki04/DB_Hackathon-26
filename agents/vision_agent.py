import json
import os
import re
import time
from typing import Any, Dict, Union
from PIL import Image

from config import MODEL_NAME
from services.gemini_service import get_gemini_client


class VisionAgent:
    """Agent responsible for inspecting architecture diagrams using Gemini Vision API."""

    def __init__(self, prompt_path: str = "prompts/vision_prompt.txt"):
        self.prompt_path = prompt_path

    def _load_prompt(self) -> str:
        """Load the vision system prompt from file."""
        if not os.path.exists(self.prompt_path):
            raise FileNotFoundError(f"Vision prompt file not found at: {self.prompt_path}")
        with open(self.prompt_path, "r", encoding="utf-8") as f:
            return f.read().strip()

    def analyze_architecture(self, image_input: Union[Image.Image, str]) -> Dict[str, Any]:
        """Analyze cloud architecture diagram image using Gemini 3.5 Flash."""
        if image_input is None:
            raise ValueError("Invalid image input provided to VisionAgent.")

        if isinstance(image_input, str):
            if not os.path.exists(image_input):
                raise FileNotFoundError(f"Image file not found at: {image_input}")
            image = Image.open(image_input)
        else:
            image = image_input

        start_time = time.time()
        prompt = self._load_prompt()
        client = get_gemini_client()

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, image]
            )
        except Exception as e:
            raise RuntimeError(f"Gemini API request failed: {str(e)}") from e

        raw_text = response.text or ""
        cleaned_text = self._clean_markdown(raw_text)

        try:
            parsed_data = json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Failed to parse JSON response from Gemini Vision: {str(e)}. "
                f"Raw output: {raw_text[:200]}"
            ) from e

        processing_time = round(time.time() - start_time, 2)

        return {
            "architecture_name": parsed_data.get("architecture_name", "Cloud Architecture Diagram"),
            "resources": parsed_data.get("resources", []),
            "model": MODEL_NAME,
            "processing_time": processing_time
        }

    @staticmethod
    def _clean_markdown(text: str) -> str:
        """Remove markdown code blocks or wrapping text if returned by Gemini."""
        text = text.strip()
        # Remove markdown triple backtick fences if present
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
        return text.strip()
