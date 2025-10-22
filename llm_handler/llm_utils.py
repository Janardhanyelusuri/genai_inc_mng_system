import google.generativeai as genai
import json
import re
from config import GOOGLE_API_KEY, LLM_MODEL, LLM_TEMPERATURE

genai.configure(api_key=GOOGLE_API_KEY)

class LLMClient:
    def __init__(self):
        self.model = genai.GenerativeModel(
            LLM_MODEL,
            generation_config=genai.GenerationConfig(
                temperature=LLM_TEMPERATURE,
            )
        )
    
    def invoke(self, prompt: str) -> str:
        """
        Simple LLM invocation - just like the other project
        """
        try:
            print(f"\n[LLM PROMPT] {prompt[:300]}...")
            response = self.model.generate_content(prompt)
            result = response.text.strip()
            print(f"[LLM RESPONSE] {result}")
            return result
        except Exception as e:
            print(f"[LLM ERROR] {e}")
            # Return a simple fallback that matches your expected JSON format
            return '{"type": "none", "last_field": "Hello! How can I help with IT support today?"}'

    def extract_json(self, text: str) -> dict:
        """
        Extract JSON from LLM response - exactly like the other project
        """
        try:
            # Remove markdown code blocks
            text = re.sub(r'```json\s*', '', text)
            text = re.sub(r'```\s*', '', text)
            text = text.strip()
            
            # Try to find JSON object
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
            
            # Try direct parse
            return json.loads(text)
        except Exception as e:
            print(f"[JSON EXTRACT ERROR] {e}")
            return {}

# ===== Singleton Instance =====
llm = LLMClient()