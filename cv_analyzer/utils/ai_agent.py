from openai import OpenAI
from typing import List, Dict, Generator

class CVAnalyzerAgent:
    def __init__(self, api_key: str, cv_text: str, model_name: str = "gemini-2.5-flash"):
        """
        Initializes the AI Agent using Gemini's OpenAI-compatible endpoint.
        """
        self.client = OpenAI(
            api_key=api_key,
            # 🔄 This line redirects the OpenAI library to talk to Google Gemini
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
        )
        self.model_name = model_name
        self.cv_text = cv_text
        
        # System Prompt
        self.system_prompt = (
            "You are a professional, empathetic, and expert AI Career Advisor. "
            "Your target objective is to evaluate and provide detailed feedback on the candidate's CV.\n\n"
            "CRITICAL CONTEXT (The Candidate's CV):\n"
            f"\"\"\"\n{self.cv_text}\n\"\"\"\n\n"
            "INSTRUCTIONS:\n"
            "1. Answer user inquiries using ONLY the context provided in the CV above.\n"
            "2. If an inquiry is completely unrelated to career development or this CV, politely redirect.\n"
            "3. Provide strategic advice, highlight missing gaps, or optimize formatting parameters constructively.\n"
            "4. Keep your responses precise, professional, and well-structured using markdown notation."
        )

    def generate_initial_analysis(self) -> str:
        """
        Executes a zero-turn prompt to build a quick summary when the CV is uploaded.
        """
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": "Please review my CV and generate a brief summary highlighting my top 3 strengths, formatting critique, and obvious areas of improvement."}
        ]
        
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=0.3
        )
        return response.choices[0].message.content

    def stream_chat_response(self, conversation_history: List[Dict[str, str]]) -> Generator[str, None, None]:
        """
        Streams conversational responses for multi-turn chats.
        """
        messages = [{"role": "system", "content": self.system_prompt}] + conversation_history
        
        response_stream = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=0.5,
            stream=True
        )
        
        for chunk in response_stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content