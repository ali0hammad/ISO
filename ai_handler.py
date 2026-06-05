import os
import requests
import google.generativeai as genai

class AIHandler:
    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.grok_key = os.getenv("GROK_API_KEY")

        self.gemini_model = None
        if self.gemini_key:
            try:
                genai.configure(api_key=self.gemini_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
            except Exception as e:
                print(f"Failed to initialize Gemini: {e}")

    def generate_response(self, prompt: str) -> str:
        """
        Generate a response from either Gemini or Grok.
        Prioritizes Gemini, then falls back to Grok.
        """
        if self.gemini_key and self.gemini_model:
            try:
                response = self.gemini_model.generate_content(prompt)
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                print(f"Gemini API Error: {e}")

        if self.grok_key:
            try:
                url = "https://api.x.ai/v1/chat/completions"
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.grok_key}"
                }
                data = {
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are ISO, a helpful AI assistant. Keep responses concise and conversational."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "model": "grok-beta", # Can be grok-beta or grok-1 based on availability
                    "stream": False,
                    "temperature": 0.7
                }
                response = requests.post(url, headers=headers, json=data)
                if response.status_code == 200:
                    result = response.json()
                    if "choices" in result and len(result["choices"]) > 0:
                        return result["choices"][0]["message"]["content"].strip()
                else:
                    print(f"Grok API Error: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"Grok API Error: {e}")

        return "I am sorry, but I am unable to generate a response at this moment. Please check your API keys."
