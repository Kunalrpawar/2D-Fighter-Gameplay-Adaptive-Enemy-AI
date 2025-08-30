"""
AI Pattern Analysis Module for AI Fighter Game
Implements Markov Chain and Rule-Based hybrid AI system
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict
import json
import random

# Define possible game states/actions
ACTIONS = ['punch', 'kick', 'block', 'jump', 'move_left', 'move_right', 'idle']

class MarkovChain:
    def __init__(self, states=ACTIONS):
        self.states = states
        self.n_states = len(states)
        # Initialize transition matrix with zeros
        self.transition_matrix = pd.DataFrame(
            np.zeros((self.n_states, self.n_states)),
            columns=states,
            index=states
        )
        # Keep track of state transitions for learning
        self.state_transitions = defaultdict(lambda: defaultdict(int))
    
    def update(self, current_state, next_state):
        """Update transition counts"""
        self.state_transitions[current_state][next_state] += 1
    
    def calculate_probabilities(self):
        """Calculate transition probabilities from counts"""
        for current in self.states:
            total = sum(self.state_transitions[current].values())
            if total > 0:
                for next_state in self.states:
                    prob = self.state_transitions[current][next_state] / total
                    self.transition_matrix.loc[current, next_state] = prob

class PatternAnalyzer:
    def __init__(self, markov_chain):
        self.mc = markov_chain
        self.action_history = []
        self.pattern_memory = defaultdict(int)
    
    def add_action(self, action):
        """Add a new action to the history and update transitions"""
        if self.action_history:  # If we have a previous action
            prev_action = self.action_history[-1]
            self.mc.update(prev_action, action)
        
        self.action_history.append(action)
        if len(self.action_history) > 3:  # Track patterns of length 3
            pattern = tuple(self.action_history[-3:])
            self.pattern_memory[pattern] += 1
    
    def get_most_likely_next(self, current_state):
        """Predict most likely next action"""
        probs = self.mc.transition_matrix.loc[current_state]
        return probs.idxmax() if probs.max() > 0 else 'idle'
    
    def get_common_patterns(self, top_n=3):
        """Get most common action patterns"""
        patterns = sorted(self.pattern_memory.items(), key=lambda x: x[1], reverse=True)
        return patterns[:top_n]

class RuleSystem:
    def __init__(self):
        self.rules = {
            'defensive': {
                'punch': 'block',
                'kick': 'jump',
                'block': 'punch',
                'jump': 'kick'
            },
            'aggressive': {
                'punch': 'kick',
                'kick': 'punch',
                'block': 'punch',
                'jump': 'kick'
            },
            'balanced': {
                'punch': 'block',
                'kick': 'jump',
                'block': 'kick',
                'jump': 'punch'
            }
        }
        self.style = 'balanced'
        self.health_threshold = 50  # Health percentage to switch styles
    
    def get_counter(self, action, player_health, ai_health):
        """Get appropriate counter based on current situation"""
        # Update fighting style based on health
        if ai_health < self.health_threshold:
            self.style = 'aggressive'
        elif player_health < self.health_threshold:
            self.style = 'defensive'
        else:
            self.style = 'balanced'
        
        return self.rules[self.style].get(action, 'idle')

class HybridAI:
    def __init__(self, markov_analyzer, rule_system):
        self.analyzer = markov_analyzer
        self.rules = rule_system
        self.markov_weight = 0.6  # Weight for Markov prediction
        self.rules_weight = 0.4   # Weight for rule-based decision
    
    def decide_action(self, current_state, player_health, ai_health):
        """Make a decision using both systems"""
        # Get Markov prediction
        markov_prediction = self.analyzer.get_most_likely_next(current_state)
        
        # Get rule-based counter
        rule_counter = self.rules.get_counter(current_state, player_health, ai_health)
        
        # Combine decisions based on weights and situation
        if player_health < 30 or ai_health < 30:  # Critical situation
            # Trust rules more in critical situations
            self.markov_weight = 0.3
            self.rules_weight = 0.7
        else:
            # Normal weights
            self.markov_weight = 0.6
            self.rules_weight = 0.4
        
        # Random choice weighted by our confidence in each system
        choices = [markov_prediction, rule_counter]
        weights = [self.markov_weight, self.rules_weight]
        
        return np.random.choice(choices, p=weights)

class GameDataTrainer:
    def __init__(self, hybrid_ai):
        self.ai = hybrid_ai
        self.training_data = []
        self.performance_metrics = defaultdict(list)
    
    def add_game_sequence(self, sequence, success_rate):
        """Add a sequence of game actions and their success rate"""
        self.training_data.append((sequence, success_rate))
        
        # Update Markov Chain with sequence
        for i in range(len(sequence)-1):
            self.ai.analyzer.add_action(sequence[i])
        
        # Update performance metrics
        self.performance_metrics['success_rate'].append(success_rate)
    
    def optimize_weights(self):
        """Optimize the weights between Markov and Rule systems"""
        avg_success = np.mean(self.performance_metrics['success_rate'][-10:]) if self.performance_metrics['success_rate'] else 0.5
        
        if avg_success < 0.5:  # If AI is performing poorly
            # Adjust weights to favor rules more
            self.ai.markov_weight = max(0.3, self.ai.markov_weight - 0.1)
            self.ai.rules_weight = min(0.7, self.ai.rules_weight + 0.1)
        else:
            # If performing well, maintain current balance
            self.ai.markov_weight = 0.6
            self.ai.rules_weight = 0.4

class AIPredictor:
    def __init__(self, hybrid_ai, trainer):
        self.ai = hybrid_ai
        self.trainer = trainer
        self.prediction_history = []
        self.confidence_threshold = 0.6
    
    def predict_next_action(self, current_state, player_health, ai_health):
        """Predict next action with confidence score"""
        # Get Markov prediction confidence
        markov_probs = self.ai.analyzer.mc.transition_matrix.loc[current_state]
        markov_confidence = markov_probs.max()
        
        # Make hybrid decision
        decision = self.ai.decide_action(current_state, player_health, ai_health)
        
        # Calculate overall confidence
        confidence = (
            markov_confidence * self.ai.markov_weight +
            0.8 * self.ai.rules_weight  # Base confidence in rules
        )
        
        # Store prediction
        self.prediction_history.append({
            'state': current_state,
            'prediction': decision,
            'confidence': confidence
        })
        
        return decision, confidence
    
    def get_prediction_stats(self):
        """Get statistics about predictions"""
        if not self.prediction_history:
            return {}
        
        confidences = [p['confidence'] for p in self.prediction_history]
        return {
            'avg_confidence': float(np.mean(confidences)),
            'high_confidence_rate': float(np.mean([c > self.confidence_threshold for c in confidences])),
            'total_predictions': len(self.prediction_history)
        }
