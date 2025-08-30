"""
AI Integration Module - Connects game with advanced AI pattern analysis
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from collections import defaultdict
import numpy as np
from .ai_pattern_analysis import MarkovChain, PatternAnalyzer, RuleSystem, HybridAI, GameDataTrainer, AIPredictor

class AIIntegration:
    def __init__(self):
        # Initialize AI components
        self.markov_chain = MarkovChain()
        self.analyzer = PatternAnalyzer(self.markov_chain)
        self.rule_system = RuleSystem()
        self.hybrid_ai = HybridAI(self.analyzer, self.rule_system)
        self.trainer = GameDataTrainer(self.hybrid_ai)
        self.predictor = AIPredictor(self.hybrid_ai, self.trainer)
        
        # Game state tracking
        self.current_sequence = []
        self.last_health = {'player': 100, 'ai': 100}
        self.success_metrics = []
        
    def process_combat_state(self, player_action, player_health, ai_health):
        """Process current combat state and determine AI's next action"""
        # Record player action
        if player_action:
            self.current_sequence.append(player_action)
            
            # Calculate success metrics
            health_diff_ai = ai_health - self.last_health['ai']
            health_diff_player = self.last_health['player'] - player_health
            
            success_rate = 0.5
            if health_diff_player > 0:  # AI did damage
                success_rate += 0.3
            if health_diff_ai >= 0:  # AI avoided damage
                success_rate += 0.2
            
            self.success_metrics.append(success_rate)
        
        # Update stored health
        self.last_health = {'player': player_health, 'ai': ai_health}
        
        # Get AI's next action
        current_state = self.current_sequence[-1] if self.current_sequence else 'idle'
        action, confidence = self.predictor.predict_next_action(
            current_state, player_health, ai_health
        )
        
        # Train system if we have enough data
        if len(self.current_sequence) >= 4:
            avg_success = sum(self.success_metrics[-4:]) / 4
            self.trainer.add_game_sequence(self.current_sequence[-4:], avg_success)
            self.trainer.optimize_weights()
            
            # Prevent sequence from growing too large
            if len(self.current_sequence) > 10:
                self.current_sequence = self.current_sequence[-4:]
        
        return action
    
    def get_performance_stats(self):
        """Get AI performance statistics"""
        return self.predictor.get_prediction_stats()
