from __future__ import annotations
import os
from typing import Any, Dict, Optional
import json

try:
    import google.generativeai as genai  # type: ignore
    from PIL import Image
except Exception:  # pragma: no cover - optional at this stage
    genai = None  # lazy import
    Image = None


class GeminiClient:
    """Minimal Gemini client wrapper.

    Reads API key from env GEMINI_API_KEY or config.gemini.api_key.
    """

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self.api_key = os.getenv("GEMINI_API_KEY") or (self.config.get("gemini", {}) or {}).get("api_key")
        self.model = (self.config.get("gemini", {}) or {}).get("model", "gemini-1.5-flash")
        if genai and self.api_key:
            genai.configure(api_key=self.api_key)
        self._model = None

    def _get_model(self, model_name: Optional[str] = None):
        if not genai:
            raise RuntimeError("google-generativeai is not installed. Add it to requirements.")
        if not self.api_key:
            raise RuntimeError("Missing GEMINI_API_KEY or config.gemini.api_key")
        
        # Use the provided model_name or the default one
        target_model = model_name or self.model
        
        # Return a new model instance for the specific model name
        return genai.GenerativeModel(target_model)

    def generate(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        model = self._get_model()
        if system_instruction:
            # If system instruction supported by model, prepend contextually
            prompt_text = f"System: {system_instruction}\nUser: {prompt}"
        else:
            prompt_text = prompt
        resp = model.generate_content(prompt_text)
        return getattr(resp, "text", "") or str(resp)

    def generate_with_image(self, prompt: str, image_bytes: bytes, system_instruction: Optional[str] = None) -> str:
        """Generate content with a text prompt and an image."""
        if not Image:
            raise RuntimeError("Pillow is not installed. Add it to requirements for image support.")
        
        # Ensure we use a vision-capable model
        vision_model = self._get_model("gemini-pro-vision") 
        
        img = Image.open(io.BytesIO(image_bytes))
        
        contents = [prompt, img]
        if system_instruction:
            contents.insert(0, system_instruction)
            
        resp = vision_model.generate_content(contents)
        return getattr(resp, "text", "") or str(resp)

    def generate_json(self, prompt: str, system_instruction: Optional[str] = None, max_retries: int = 2) -> Dict[str, Any]:
        """Ask the model to return a JSON object and parse it robustly."""
        instr = (system_instruction or "") + "\nRespond ONLY with a valid JSON object, no markdown or prose."
        for _ in range(max_retries + 1):
            text = self.generate(prompt, instr)
            # Direct parse
            try:
                return json.loads(text)
            except Exception:
                pass
            # Heuristic: extract first {...} block
            try:
                start = text.find("{")
                end = text.rfind("}")
                if start != -1 and end != -1 and end > start:
                    candidate = text[start : end + 1]
                    return json.loads(candidate)
            except Exception:
                pass
        return {}

    def rag_refine(self, input_text: str, top_k: int = 5, rag_config: Dict[str, Any] | None = None) -> str:
        """
        Refine input (hypothesis/payload) using RAG: retrieve relevant docs, augment prompt, generate via Gemini.
        
        Args:
            input_text: Original hypothesis or payload to refine.
            top_k: Number of top documents to retrieve (default: 5).
            rag_config: Optional config for RAGSystem (e.g., model name).
        
        Returns:
            Refined output from Gemini.
        """
        from abbh.learning.rag_system import RAGSystem
        rag = RAGSystem(rag_config)
        return rag.refine_with_rag(input_text, self, top_k)