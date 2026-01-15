import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Get your API key
API_KEY = os.getenv('GROQ_API_KEY')

print(f"API Key loaded: {'YES' if API_KEY else 'NO'}")
if API_KEY:
    print(f"Key starts with: {API_KEY[:10]}...")
    print(f"Key length: {len(API_KEY)}")
else:
    print("ERROR: No API key found!")
    print("\nYour .env file should contain:")
    print("GROQ_API_KEY=your_actual_key_here")
    exit(1)

# Test Groq API directly
from groq import Groq

try:
    client = Groq(api_key=API_KEY)
    
    response = client.chat.completions.create(
        model="mixtral-8x7b-32768",
        messages=[{"role": "user", "content": "Say 'API is working!'"}],
        max_tokens=20,
        temperature=0.1
    )
    
    print(f"\n✅ SUCCESS! Response: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\nPossible issues:")
    print("1. Invalid API key")
    print("2. No internet connection")
    print("3. Rate limit exceeded")
    print("4. Groq service down")