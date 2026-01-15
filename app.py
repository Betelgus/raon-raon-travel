from flask import Flask, render_template, request, jsonify, session
import requests
import json
from datetime import datetime
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key')

# =============================================
# GROQ API CONFIGURATION
# =============================================
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# Available Groq models (updated December 2024)
AVAILABLE_MODELS = [
    "llama-3.3-70b-versatile",    # Best overall quality (RECOMMENDED)
    "llama-3.1-8b-instant",       # Fast and efficient
    "llama-3.2-1b-preview",       # Very fast for testing
    "llama-3.2-3b-preview",       # Fast with decent quality
    "gemma2-9b-it",               # Good alternative
]

# Default model (change this if you want to try others)
GROQ_MODEL = "llama-3.3-70b-versatile"  # ← BEST CHOICE FOR QUALITY

if not GROQ_API_KEY:
    print("⚠️ WARNING: No GROQ_API_KEY found in environment")
    GROQ_API_KEY = "gsk_your_actual_key_here"  # TEMPORARY - REPLACE WITH YOUR KEY

print(f"🔑 API Key: {'✓ LOADED' if GROQ_API_KEY else '✗ NOT LOADED'}")
if GROQ_API_KEY and GROQ_API_KEY != "gsk_your_actual_key_here":
    print(f"   Key preview: {GROQ_API_KEY[:15]}...")
    print(f"🤖 Selected model: {GROQ_MODEL}")
else:
    print("   ⚠️ Using placeholder key - UPDATE WITH YOUR ACTUAL KEY!")

# Enhanced System Prompt for Travel Assistant
SYSTEM_PROMPT = """You are Raon-Raon, an expert AI travel assistant. Help users with:

🌍 **Destination Recommendations** - Suggest places based on budget, interests, season
🏨 **Hotel & Accommodation** - Recommend areas, hotel types, price ranges  
🎯 **Activities & Attractions** - Suggest must-see spots, hidden gems, local experiences
📝 **Travel Planning** - Itineraries, transportation, packing lists, safety tips
💰 **Budget Advice** - Cost estimates, money-saving tips

Always be specific, practical, and provide real examples. Suggest 2-3 options. Include approximate costs when possible. Be enthusiastic but professional.

Format responses with clear sections and use emojis to make it engaging."""

class TravelChatbot:
    def __init__(self):
        self.conversation_history = []
        
    def initialize_conversation(self):
        """Initialize conversation"""
        self.conversation_history = [
            {"role": "assistant", "content": "Hello! I'm Raon-Raon, your AI travel companion! 🌍✈️ I can help you with destination recommendations, hotel suggestions, activities, travel tips, and more. Where would you like to explore today?"}
        ]
        
    def add_message(self, role, content):
        """Add a message to conversation history"""
        self.conversation_history.append({"role": role, "content": content})
    
    def get_chat_response(self, user_message):
        """Get response from Groq API using direct requests"""
        try:
            print(f"\n🎯 User message: '{user_message}'")
            
            # Add user message to history
            self.add_message("user", user_message)
            
            # Prepare messages for Groq API
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                *self.conversation_history
            ]
            
            print(f"📡 Sending request to Groq API (Model: {GROQ_MODEL})...")
            
            # Prepare headers and payload
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": GROQ_MODEL,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 800,
                "top_p": 0.8
            }
            
            # Make API call
            response = requests.post(
                GROQ_API_URL,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            print(f"📊 Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ API call successful!")
                
                bot_reply = result["choices"][0]["message"]["content"]
                print(f"🤖 Reply length: {len(bot_reply)} characters")
                
                # Add assistant response to history
                self.add_message("assistant", bot_reply)
                
                # Keep history manageable
                if len(self.conversation_history) > 13:
                    self.conversation_history = [self.conversation_history[0]] + self.conversation_history[-12:]
                
                return bot_reply
                
            else:
                error_text = response.text
                print(f"❌ API Error {response.status_code}: {error_text}")
                
                # Try to parse error
                try:
                    error_json = json.loads(error_text)
                    if 'error' in error_json and 'message' in error_json['error']:
                        error_msg = error_json['error']['message']
                        if 'model' in error_msg.lower() and 'decommissioned' in error_msg.lower():
                            return f"❌ Model error: The selected model is no longer available. Please switch to a different model from the available list."
                except:
                    pass
                    
                if response.status_code == 401:
                    return "❌ Invalid API key. Please check your configuration."
                elif response.status_code == 429:
                    return "⚠️ Rate limit exceeded. Please wait a moment."
                else:
                    return f"⚠️ API error (Status {response.status_code}). Please try again."
                    
        except requests.exceptions.Timeout:
            print("❌ Request timeout")
            return "⏱️ Request timeout. Please try again."
        except requests.exceptions.ConnectionError:
            print("❌ Connection error")
            return "🔌 Connection failed. Check your internet."
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return f"⚠️ Technical issue: {str(e)[:100]}"

# Initialize chatbot
chatbot = TravelChatbot()

@app.route('/')
def home():
    """Render the main chat interface"""
    if 'chat_initialized' not in session:
        chatbot.initialize_conversation()
        session['chat_initialized'] = True
        session['conversation_start'] = datetime.now().isoformat()
    
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        print(f"👤 User: '{user_message}'")
        
        # Get chatbot response
        bot_reply = chatbot.get_chat_response(user_message)
        
        return jsonify({
            'reply': bot_reply,
            'timestamp': datetime.now().isoformat(),
            'model': GROQ_MODEL
        })
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/new_chat', methods=['POST'])
def new_chat():
    """Start a new conversation"""
    chatbot.initialize_conversation()
    session['conversation_start'] = datetime.now().isoformat()
    
    return jsonify({
        'status': 'success',
        'message': 'New conversation started',
        'welcome_message': chatbot.conversation_history[0]["content"]
    })

@app.route('/test')
def test_api():
    """Test API connection with current model"""
    try:
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "user", "content": "Say only 'Groq API is working perfectly!'"}
            ],
            "max_tokens": 10,
            "temperature": 0.1
        }
        
        response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            bot_response = result["choices"][0]["message"]["content"]
            
            return jsonify({
                'status': 'success',
                'message': f'✅ Groq API is working with model: {GROQ_MODEL}! 🎉',
                'response': bot_response,
                'model': GROQ_MODEL
            })
        else:
            error_text = response.text
            try:
                error_json = json.loads(error_text)
                error_msg = error_json.get('error', {}).get('message', error_text)
            except:
                error_msg = error_text[:200]
                
            return jsonify({
                'status': 'error',
                'message': f'API failed: {error_msg}',
                'status_code': response.status_code,
                'model': GROQ_MODEL
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'API test failed: {str(e)}'
        })

@app.route('/models')
def list_models():
    """List available Groq models"""
    return jsonify({
        'status': 'success',
        'available_models': AVAILABLE_MODELS,
        'current_model': GROQ_MODEL,
        'recommended': 'llama-3.3-70b-versatile'
    })

@app.route('/switch_model', methods=['POST'])
def switch_model():
    """Switch to a different model"""
    global GROQ_MODEL
    
    try:
        data = request.get_json()
        new_model = data.get('model', '').strip()
        
        if not new_model:
            return jsonify({
                'status': 'error',
                'message': 'No model specified'
            }), 400
        
        if new_model in AVAILABLE_MODELS:
            old_model = GROQ_MODEL
            GROQ_MODEL = new_model
            
            # Reinitialize conversation with new model
            chatbot.initialize_conversation()
            
            return jsonify({
                'status': 'success',
                'message': f'✅ Switched from {old_model} to {new_model}',
                'old_model': old_model,
                'new_model': new_model
            })
        else:
            return jsonify({
                'status': 'error',
                'message': f'Model not available. Choose from: {", ".join(AVAILABLE_MODELS)}',
                'available_models': AVAILABLE_MODELS
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to switch model: {str(e)}'
        }), 500

@app.route('/test_all_models')
def test_all_models():
    """Test all available models to find which works"""
    results = []
    
    for model in AVAILABLE_MODELS:
        try:
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": [
                    {"role": "user", "content": "Say 'OK'"}
                ],
                "max_tokens": 5,
                "temperature": 0.1
            }
            
            response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=5)
            
            if response.status_code == 200:
                results.append({
                    'model': model,
                    'status': 'working',
                    'response': 'OK'
                })
            else:
                results.append({
                    'model': model,
                    'status': 'failed',
                    'error': f'Status {response.status_code}'
                })
                
        except Exception as e:
            results.append({
                'model': model,
                'status': 'error',
                'error': str(e)
            })
    
    return jsonify({
        'status': 'complete',
        'results': results,
        'recommended': 'llama-3.3-70b-versatile'
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Starting Raon-Raon Travel Chatbot...")
    print("⚡ Using Groq API with updated models")
    print("="*60)
    
    print(f"\n🔑 API Key: {'✓ LOADED' if GROQ_API_KEY and GROQ_API_KEY != 'gsk_your_actual_key_here' else '⚠️ UPDATE NEEDED'}")
    print(f"🤖 Selected model: {GROQ_MODEL}")
    print(f"📋 Available models: {', '.join(AVAILABLE_MODELS)}")
    print(f"🌐 Server: http://localhost:5000")
    print(f"🧪 Test endpoint: http://localhost:5000/test")
    print(f"📋 Models list: http://localhost:5000/models")
    print(f"🔍 Test all models: http://localhost:5000/test_all_models")
    
    if not GROQ_API_KEY or GROQ_API_KEY == "gsk_your_actual_key_here":
        print("\n⚠️ IMPORTANT: Update your API key!")
        print("   1. Your current key: gsk_m2NLwm...")
        print("   2. Edit .env file with: GROQ_API_KEY=gsk_m2NLwm...your_full_key")
        print("   3. Or edit line 25 in this file")
    
    print("\n💡 Quick test commands:")
    print('   curl -X POST http://localhost:5000/chat -H "Content-Type: application/json"')
    print('        -d \'{"message": "Hello"}\'')
    
    print("\n" + "="*60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)