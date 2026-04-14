import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ API Key not found in .env file")
        return
    
    print("✅ API Key found")
    
    client = Groq(api_key=api_key)
    
    try:
        completion = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[
                {"role": "user", "content": "Say 'JARVIS is online and ready!'"}
            ],
            temperature=0.7,
            max_tokens=50
        )
        
        print("✅ Groq API working!")
        print(f"Response: {completion.choices[0].message.content}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_groq()