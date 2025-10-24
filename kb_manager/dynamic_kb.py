import google.generativeai as genai
import json
import re
from config import GOOGLE_API_KEY, LLM_MODEL

class DynamicKBGenerator:
    def __init__(self):
        genai.configure(api_key=GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(LLM_MODEL)
    
    def generate_kb_entry(self, user_issue: str) -> dict:
        """
        Analyze user issue and generate dynamic KB entry with required info and solution steps
        """
        prompt = f"""
You are an expert IT Helpdesk analyst. Analyze the user's issue and create a structured knowledge base entry.
thing 
User Issue: "{user_issue}"

Generate a JSON response with:
1. required_info: 2-3 essential questions needed to understand and resolve this specific issue
2. solution_steps: 3-5 logical steps to diagnose and resolve this type of issue
3. use_case: A clear, concise title for this issue type

Guidelines for required_info:
- Ask for specific, actionable information
- Limit to 2-3 most critical questions
- Make questions clear and easy for users to answer
- Focus on information needed for troubleshooting

Guidelines for solution_steps:
- Create practical, step-by-step instructions
- Start with basic checks, move to advanced troubleshooting
- Include escalation steps if needed
- Keep it realistic for IT support

Example for "Outlook not opening":
{{
  "use_case": "Email Client Startup Failure",
  "required_info": ["Operating System", "Error Message", "When did it start?"],
  "solution_steps": [
    "1. Check internet connectivity and restart computer",
    "2. Verify Outlook version and install updates", 
    "3. Clear Outlook cache and profile data",
    "4. Reinstall Outlook if issue persists"
  ]
}}

Return ONLY valid JSON, no other text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
          
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                kb_entry = json.loads(json_match.group())
                
               
                return {
                    "use_case": kb_entry.get("use_case", "IT Support Issue"),
                    "required_info": kb_entry.get("required_info", ["Issue details", "System information"]),
                    "solution_steps": kb_entry.get("solution_steps", [
                        "1. Gather information about the issue",
                        "2. Diagnose the root cause", 
                        "3. Implement appropriate solution"
                    ])
                }
            else:
                return self._get_fallback_entry(user_issue)
                
        except Exception as e:
            print(f"❌ Error generating dynamic KB entry: {e}")
            return self._get_fallback_entry(user_issue)
    
    def _get_fallback_entry(self, user_issue: str) -> dict:
        """Fallback entry when LLM generation fails"""
        return {
            "use_case": "IT Support Request",
            "required_info": [
                "Please describe the issue in detail",
                "What device or system is affected?",
                "When did this problem start?"
            ],
            "solution_steps": [
                "1. Collect detailed information about the issue",
                "2. Analyze the symptoms and identify possible causes",
                "3. Implement troubleshooting steps based on the analysis",
                "4. Verify the resolution and document the solution"
            ]
        }


dynamic_kb = DynamicKBGenerator()