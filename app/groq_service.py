import os
from dotenv import load_dotenv
from typing import Optional
import httpx

load_dotenv()

class GroqService:
    def __init__(self):
        self.client = None
        self.api_key = os.getenv("GROQ_API_KEY")
        
        if not self.api_key:
            print("⚠️ Warning: GROQ_API_KEY not found in .env file")
            return
        
        try:
            # Create custom HTTP client
            http_client = httpx.Client(
                timeout=30.0,
                follow_redirects=True
            )
            
            # Import Groq
            from groq import Groq
            
            # Initialize client
            self.client = Groq(
                api_key=self.api_key,
                http_client=http_client
            )
            
            # Use Llama 3 70B (currently active)
            # self.model = "llama3-70b-8192"
            self.model = "llama-3.1-8b-instant"  # Faster, smaller
            # self.model = "llama-3.1-70b-versatile"  # Another 70B option
            # self.model = "gemma2-9b-it"  # Google's model
            print(f"✅ Groq AI service initialized successfully with model: {self.model}")
            
        except Exception as e:
            print(f"❌ Error initializing Groq: {e}")
            self.client = None
    
    async def process_command(self, command: str, context: Optional[str] = None) -> str:
        """Process user command with Groq AI"""
        if not self.client:
            return "AI service is not configured. Please check your API key in the .env file."
            
        try:
            system_prompt = """You are JARVIS, an AI assistant from Iron Man. 
            You are helpful, witty, and efficient. Respond concisely but with personality.
            Keep responses under 150 words unless asked for more detail."""
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": command}
            ]
            
            # Add context if available
            if context:
                messages.insert(1, {"role": "assistant", "content": f"Previous context: {context}"})
            
            # Make API call
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500,
                top_p=1,
                stream=False
            )
            
            return completion.choices[0].message.content
            
        except Exception as e:
            print(f"Groq API Error: {e}")
            return f"I'm having trouble processing that request. Error: {str(e)}"

