"""
AI Chat Integration using Gemini API
Handles communication with the AI opponent
"""

import requests
import json
import random
import threading
from .config import GEMINI_API_KEY, GEMINI_MODEL

class AIChatManager:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self.conversation_history = []
        self.last_response = "Ready to fight! Talk to me!"
        self.is_thinking = False
        
        # AI personality context
        self.system_prompt = """You are a fierce but friendly AI fighter in a fighting game. 
        Keep responses SHORT (1-2 sentences max). Be competitive but sportsman-like. 
        React to what the player says with fighting spirit. Use emojis occasionally. 
        Examples: 'Nice move! ', 'You're getting better!', 'Bring it on!', 'Ouch, that hurt!'"""
    
    def send_message_async(self, message, game_state=None):
        """Send message to Gemini API asynchronously"""
        if self.api_key == "YOUR_GEMINI_API_KEY_HERE":
            self.last_response = "Set up your Gemini API key to chat! "
            return
            
        def make_request():
            try:
                self.is_thinking = True
                
                # Add game context
                context = ""
                if game_state:
                    player_health = game_state.get('player_health', 100)
                    ai_health = game_state.get('ai_health', 100)
                    context = f" [Game state: Your health: {ai_health}%, Player health: {player_health}%]"
                
                # Prepare the request
                url = f"{self.base_url}/{GEMINI_MODEL}:generateContent?key={self.api_key}"
                
                headers = {
                    'Content-Type': 'application/json',
                }
                
                # Build conversation context
                full_message = self.system_prompt + context + f"\nPlayer says: {message}"
                
                data = {
                    "contents": [{
                        "parts": [{
                            "text": full_message
                        }]
                    }],
                    "generationConfig": {
                        "maxOutputTokens": 50,  # Keep responses short
                        "temperature": 0.9,
                    }
                }
                
                # Make the request
                response = requests.post(url, headers=headers, json=data, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    if 'candidates' in result and len(result['candidates']) > 0:
                        ai_response = result['candidates'][0]['content']['parts'][0]['text'].strip()
                        # Limit response length
                        if len(ai_response) > 100:
                            ai_response = ai_response[:97] + "..."
                        self.last_response = ai_response
                    else:
                        self.last_response = "I'm speechless! "
                else:
                    self.last_response = "Connection issues! "
                    
            except Exception as e:
                print(f"Chat error: {e}")
                responses = [
                    "Can't talk right now! ",
                    "Focus on fighting! ",
                    "Actions speak louder! ",
                    "Let your fists do the talking! "
                ]
                self.last_response = responses[len(self.conversation_history) % len(responses)]
            finally:
                self.is_thinking = False
        
        # Start request in background thread
        thread = threading.Thread(target=make_request)
        thread.daemon = True
        thread.start()
    
    def get_response(self):
        """Get the latest AI response"""
        if self.is_thinking:
            return "Thinking... "
        return self.last_response
    
    def get_random_taunt(self):
        """Get a random taunt for the AI"""
        taunts = [
            "Come on! ",
            "Is that all? ",
            "My turn! ",
            "Getting tired? ",
            "Nice try! 👍",
            "Bring the heat! ",
            "Let's go! ⚡",
            "Show me more! "
        ]
        return random.choice(taunts)
    
    def react_to_damage(self):
        """React when AI takes damage"""
        reactions = [
            "Ouch! Good hit! ",
            "You got me! ",
            "Nice one! ",
            "That stung! ",
            "Getting serious now! "
        ]
        self.last_response = random.choice(reactions)
    
    def react_to_victory(self):
        """React when AI is winning"""
        victory_messages = [
            "Victory is mine! 🏆",
            "Better luck next time! 😎",
            "Good fight! 🤝",
            "I win this round! ✨"
        ]
        self.last_response = random.choice(victory_messages)