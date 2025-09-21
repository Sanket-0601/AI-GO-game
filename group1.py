# You need to complete this function which should return action,

from game.go import Board, opponent_color, neighbors, cal_liberty
import random


class Agent1:
    """A strategic agent that prioritizes winning moves and aggressive play."""

    def __init__(self, color):
        self.color = color.upper()

    def get_action(self, board: Board):
        """
        Returns a strategic action based on game state analysis.

        :param board: The current Go board state.
        :return: A strategic legal action (tuple) or None if no actions are available.
        """
        actions = board.get_legal_actions()
        if not actions:
            return None
        
        # If only one action available, take it
        if len(actions) == 1:
            return actions[0]
        
        # 0) Immediate win check
        for a in actions:
            nxt = board.generate_successor_state(a, check_legal=False)
            if nxt.winner == self.color:
                return a
        
        # 1) Score & choose
        scored = []
        for a in actions:
            test_board = board.generate_successor_state(a, check_legal=False)
            score = self._evaluate_move(board, a, test_board)
            scored.append((score, a))
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[0][1]
    
    def _evaluate_move(self, board: Board, action, test_board: Board):
        """Evaluate the strategic value of a move."""
        score = 0
        
        # 1. Check if this move creates immediate threats (highest priority)
        score += self._evaluate_immediate_threats(test_board)
        
        # 2. Check if this move creates multiple threats for next turn
        score += self._evaluate_multi_threat_creation(test_board)
        
        # 3. Check territorial control and group strength
        score += self._evaluate_territorial_control(board, action)
        
        # 4. Check if move creates multiple liberties for own groups
        score += self._evaluate_liberty_creation(board, action)
        
        # 5. Check if move threatens opponent groups
        score += self._evaluate_opponent_threats(board, action)
        
        # 6. Positional value (center control, connectivity)
        score += self._evaluate_positional_value(action)
        
        # 7. Game phase adjustment
        score += self._evaluate_game_phase_strategy(board, action)
        
        return score
    
    def _evaluate_immediate_threats(self, test_board: Board):
        """Evaluate immediate threats created by this move."""
        score = 0
        
        # Count opponent groups that would have 1 liberty after this move
        opponent_groups = test_board.groups[opponent_color(self.color)]
        for group in opponent_groups:
            if group.num_liberty == 1:
                score += 70  # High value for creating capture opportunities
        
        return score
    
    def _evaluate_multi_threat_creation(self, test_board: Board):
        """Evaluate if this move creates multiple threats for the next turn."""
        score = 0
        
        # Count how many opponent groups would have exactly 2 liberties after this move
        # This creates a situation where we can threaten multiple captures next turn
        opponent_groups = test_board.groups[opponent_color(self.color)]
        threatened_groups = 0
        
        for group in opponent_groups:
            if group.num_liberty == 2:
                threatened_groups += 1
                score += 30  # High value for creating multiple threats
        
        # Bonus for creating many threats simultaneously
        if threatened_groups >= 2:
            score += 30
        
        return score
    
    def _evaluate_territorial_control(self, board: Board, action):
        """Evaluate territorial control gained by this move."""
        score = 0
        
        # Count how many empty spaces this move influences
        influenced_spaces = 0
        for neighbor in neighbors(action):
            if not board.exist_stone(neighbor):
                influenced_spaces += 1
        
        score += influenced_spaces * 2
        
        return score
    
    def _evaluate_liberty_creation(self, board: Board, action):
        """Evaluate how many liberties this move creates for own groups."""
        score = 0
        
        # Check how many own groups this move connects to or creates liberties for
        own_groups = board.groups[self.color]
        for group in own_groups:
            if action in group.liberties:
                # This move connects to an existing group
                score += 10
                # Bonus for connecting to groups with few liberties
                if group.num_liberty <= 2:
                    score += 15
        
        return score
    
    def _evaluate_opponent_threats(self, board: Board, action):
        """Evaluate threats to opponent groups."""
        score = 0
        
        # Check if this move reduces liberties of opponent groups
        opponent_groups = board.groups[opponent_color(self.color)]
        for group in opponent_groups:
            if action in group.liberties:
                # This move reduces opponent's liberties
                score += 8
                # Higher bonus for threatening groups with few liberties
                if group.num_liberty <= 3:
                    score += 15
                # Even higher bonus for groups with 2 liberties (next turn capture)
                if group.num_liberty == 2:
                    score += 20
        
        return score
    
    def _evaluate_positional_value(self, action):
        """Evaluate the positional value of a move."""
        score = 0
        
        # Center control bonus
        center_distance = abs(action[0] - 10) + abs(action[1] - 10)
        score += max(0, 10 - center_distance)
        
        # Edge penalty
        if action[0] <= 2 or action[0] >= 18 or action[1] <= 2 or action[1] >= 18:
            score -= 5
        
        return score
    
    def _evaluate_game_phase_strategy(self, board: Board, action):
        """Evaluate move based on game phase (early vs late game)."""
        score = 0
        
        # Count total stones on board to determine game phase
        total_stones = sum(len(group.points) for group in board.groups['BLACK'] + board.groups['WHITE'])
        
        if total_stones < 20:  # Early game
            # Focus more on center control and expansion
            center_distance = abs(action[0] - 10) + abs(action[1] - 10)
            score += max(0, 8 - center_distance)
        else:  # Mid to late game
            # Focus more on tactical play and captures
            # This is already handled by other evaluation methods
            pass
        
        return score