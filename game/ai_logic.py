"""
AI Combat Logic - Advanced opponent behavior and pattern recognition
"""

import random
import math
from .config import *
from .ai_integration import AIIntegration

class AILogic:
    def __init__(self, enemy_fighter):
        self.enemy = enemy_fighter
        self.decision_cooldown = 0
        self.aggression_level = 0.4  # Reduced aggression
        self.pattern_memory = []  # Store last 10 player actions
        self.reaction_time = random.randint(25, 40)  # Slower reactions
        self.move_speed_multiplier = 1.0  # Normal movement speed
        self.learning_rate = 0.1  # How quickly AI adapts to player patterns
        
        # Initialize advanced AI system
        self.ai_system = AIIntegration()
        
    def update_ai_behavior(self, player):
        """Main AI decision making system"""
        self.decision_cooldown -= 1
        
        # Only make decisions periodically
        if self.decision_cooldown > 0:
            return
        
        # Reset decision timer with some randomness
        self.decision_cooldown = random.randint(10, 20)  # Much faster decisions
        
        # Get current game state
        distance = abs(self.enemy.x - player.x)
        
        # Determine player's current action from state
        player_action = self._get_player_action(player)
        
        # Aggressive close-range combat
        if distance < ATTACK_RANGE:
            if not self.enemy.is_attacking and not self.enemy.is_blocking:
                # 80% chance to attack when in range
                if random.random() < 0.8:
                    if random.random() < 0.6:
                        self.enemy.punch()
                    else:
                        self.enemy.kick()
                    return
        
        # Get AI action from advanced system
        ai_action = self.ai_system.process_combat_state(
            player_action,
            player.health,
            self.enemy.health
        )
        
        # Execute the chosen action
        self._execute_action(ai_action, distance, player)
        
    def _get_player_action(self, player):
        """Determine player's current action state"""
        if player.is_attacking and player.attack_type == 'punch':
            return 'punch'
        elif player.is_attacking and player.attack_type == 'kick':
            return 'kick'
        elif player.is_blocking:
            return 'block'
        elif player.is_jumping:
            return 'jump'
        return 'idle'
        
    def _execute_action(self, action, distance, player):
        """Execute the chosen AI action"""
        # Jump to dodge or approach
        if not self.enemy.is_jumping and random.random() < 0.15:  # 15% chance to jump
            if (distance < ATTACK_RANGE and player.is_attacking) or random.random() < 0.3:
                self.enemy.jump()
                return

        # Always try to get in range first if too far
        if distance > ATTACK_RANGE:
            # Move towards player at normal speed
            if self.enemy.x < player.x:
                self.enemy.move('right')
            else:
                self.enemy.move('left')
            return

        # In attack range - execute action
        if action == 'punch':
            self.enemy.punch()
        elif action == 'kick':  # Normal kicks now
            self.enemy.kick()
        elif action == 'block':
            if player.is_attacking and player.attack_type == 'punch':
                self.enemy.block_punch()
            else:
                self.enemy.block_kick()
        
        # If no action was taken and in range, try to attack
        if not self.enemy.is_attacking and not self.enemy.is_blocking and not self.enemy.is_jumping:
            if random.random() < 0.5:  # 50% chance to attack when idle
                if random.random() < 0.6:  # 60% punch, 40% kick
                    self.enemy.punch()
                else:
                    self.enemy.kick()
        
        # Update aggression based on health difference
        health_diff = self.enemy.health - player.health
        if health_diff > 20:
            self.aggression_level = min(0.8, self.aggression_level + 0.1)
        elif health_diff < -20:
            self.aggression_level = max(0.2, self.aggression_level - 0.1)
    
    def _analyze_player_patterns(self):
        """Analyze player attack patterns for counter-strategies"""
        if len(self.pattern_memory) > 10:
            # Analyze recent patterns
            punch_frequency = sum(1 for action in self.pattern_memory[-5:] if action == 'punch')
            kick_frequency = sum(1 for action in self.pattern_memory[-5:] if action == 'kick')
            
            # Adjust strategy based on player patterns
            if punch_frequency > 3:  # Player likes to punch
                self.enemy.block_type = 'high'
                self.aggression_level = min(1.0, self.aggression_level + self.learning_rate)
            elif kick_frequency > 3:  # Player likes to kick
                self.enemy.block_type = 'low'
                self.aggression_level = max(0.0, self.aggression_level - self.learning_rate)
                
            # Update movement strategy
            if len(self.pattern_memory) >= 2 and self.pattern_memory[-1] == self.pattern_memory[-2]:
                # Player is repeating the same move, increase counter aggression
                self.reaction_time = max(10, self.reaction_time - 2)
        total_attacks = self.enemy.player_punch_count + self.enemy.player_kick_count
        
        if total_attacks > 5:  # Need enough data
            punch_ratio = self.enemy.player_punch_count / total_attacks
            kick_ratio = self.enemy.player_kick_count / total_attacks
            
            # Update AI understanding
            if punch_ratio > 0.7:
                self.enemy.current_ai_action = "Expecting punches..."
            elif kick_ratio > 0.7:
                self.enemy.current_ai_action = "Expecting kicks..."
            else:
                self.enemy.current_ai_action = "Reading your moves..."
    
    def _close_range_behavior(self, player):
        """AI behavior when close to player"""
        # Check if player is attacking
        if player.is_attacking:
            self._counter_attack(player)
        else:
            # Decide between attack and defense
            if random.random() < self.aggression_level:
                self._choose_attack()
            else:
                self._choose_defense()
    
    def _medium_range_behavior(self, player):
        """AI behavior at medium range"""
        choice = random.random()
        
        if choice < 0.4:  # 40% chance to move closer
            if self.enemy.x > player.x:
                self.enemy.move("left")
            else:
                self.enemy.move("right")
            self.enemy.current_ai_action = "Closing in..."
        elif choice < 0.6:  # 20% chance to jump towards player
            self.enemy.jump()
            if self.enemy.x > player.x:
                self.enemy.move("left")
            else:
                self.enemy.move("right")
            self.enemy.current_ai_action = "Jump attack!"
        else:  # 40% chance to attack
            self._choose_attack()
    
    def _long_range_behavior(self, player):
        """AI behavior at long range"""
        # Always move closer
        if self.enemy.x > player.x:
            self.enemy.move("left")
        else:
            self.enemy.move("right")
        self.enemy.current_ai_action = "Approaching..."
    
    def _counter_attack(self, player):
        """Counter player's current attack"""
        total_attacks = self.enemy.player_punch_count + self.enemy.player_kick_count
        
        if total_attacks > 0:
            punch_ratio = self.enemy.player_punch_count / total_attacks
            
            # Smart blocking based on patterns
            if player.attack_type == "punch":
                if punch_ratio > 0.6 and random.random() < 0.8:
                    self.enemy.block_punch()
                else:
                    self._choose_attack()
            elif player.attack_type == "kick":
                kick_ratio = 1 - punch_ratio
                if kick_ratio > 0.6 and random.random() < 0.8:
                    self.enemy.block_kick()
                else:
                    self._choose_attack()
        else:
            # No pattern data - random response
            if random.random() < 0.5:
                if player.attack_type == "punch":
                    self.enemy.block_punch()
                else:
                    self.enemy.block_kick()
            else:
                self._choose_attack()
    
    def _choose_attack(self):
        """Choose which attack to use"""
        if not self.enemy.is_attacking and not self.enemy.is_blocking and not self.enemy.is_jumping:
            # Vary attack choice based on aggression and situation
            choice = random.random()
            
            if choice < 0.5:  # 50% chance for punch
                self.enemy.punch()
            elif choice < 0.8:  # 30% chance for kick
                self.enemy.kick()
            else:  # 20% chance to jump and attack
                self.enemy.jump()
                # Schedule an attack after jump
                self.decision_cooldown = 10
    
    def _choose_defense(self):
        """Choose defensive action"""
        total_attacks = self.enemy.player_punch_count + self.enemy.player_kick_count
        
        if total_attacks > 0:
            punch_ratio = self.enemy.player_punch_count / total_attacks
            
            # Block the more common attack type
            if punch_ratio > 0.5:
                self.enemy.block_punch()
            else:
                self.enemy.block_kick()
        else:
            # Random block
            if random.random() < 0.5:
                self.enemy.block_punch()
            else:
                self.enemy.block_kick()
    
    def react_to_hit(self, chat_manager):
        """React when AI gets hit"""
        # Increase aggression when hit
        self.aggression_level = min(1.0, self.aggression_level + 0.2)
        
        # Generate chat reaction
        if chat_manager:
            chat_manager.react_to_damage()
        
        # Change behavior temporarily
        self.decision_cooldown = 10  # React faster after being hit
    
    def taunt_player(self, chat_manager):
        """Occasionally taunt the player"""
        if random.random() < 0.1 and chat_manager:  # 10% chance per update
            taunt = chat_manager.get_random_taunt()
            chat_manager.last_response = taunt