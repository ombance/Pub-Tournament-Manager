"""
Tournament service handling business logic
"""
from typing import List, Tuple, Optional, Dict, Any
from functools import lru_cache
from models.tournament_state import TournamentState, EventType
from models.player import Player
from models.exceptions import (
    PlayerExistsError, InsufficientPlayersError, 
    InvalidGameStateError, PlayerNotFoundError
)
from utils.constants import GameMode
from i18n.translator import Translator


class TournamentService:
    """Service handling tournament business logic"""
    
    def __init__(self, state: TournamentState, translator: Translator):
        self.state = state
        self.translator = translator
    
    # Player management
    def add_player(self, name: str, avatar: str) -> Player:
        """Add a new player with validation"""
        if self.state.get_player_by_name(name):
            raise PlayerExistsError(name)
        
        return self.state.add_player(name, avatar)
    
    def add_late_player(self, name: str, avatar: str, life: int) -> Player:
        """Add a player after tournament has started"""
        if self.state.get_player_by_name(name):
            raise PlayerExistsError(name)
        
        return self.state.add_player_custom(name, avatar, life)
    
    def remove_player(self, player_name: str) -> None:
        """Remove a player by name"""
        player = self.state.get_player_by_name(player_name)
        if not player:
            raise PlayerNotFoundError(player_name)
        
        self.state.remove_player(player)
    
    # Game operations
    def start_tournament(self) -> None:
        """Start the tournament"""
        if self.state.round_number > 0:
            raise InvalidGameStateError("Tournament already started")
        
        self.state.start_tournament()
        self._prepare_next_round()
    
    def restart_tournament(self) -> None:
        """Restart the tournament"""
        self.state.round_number = 0
        self.state.round_events = []
        self.state.match_history = []
        self.state.is_intermission_state = False
        self.state.current_tables = []
        self.state.selections = {}
        
        # Reset all players
        start_life = self.state.config_val if self.state.game_mode == GameMode.DESCENDING else 0
        for player in self.state.players:
            player.life = start_life
            player.is_active = True
            player.eliminated_round = 0
        
        self.state.notify_observers(EventType.TOURNAMENT_STARTED)
    
    def _prepare_next_round(self) -> None:
        """Prepare the next round"""
        active_players = self.state.get_active_players()
        
        if len(active_players) <= 1:
            # Tournament finished
            self.state.is_intermission_state = False
            self.state.notify_observers(EventType.ROUND_COMPLETED, {"winner": active_players[0] if active_players else None})
            return
        
        self.state.round_number += 1
        self.state.generate_tables()
        self.state.is_intermission_state = False
        
        self.state.notify_observers(EventType.ROUND_STARTED, {
            "round": self.state.round_number,
            "active_players": len(active_players)
        })
    
    def process_round_results(self, selections: Dict[int, str]) -> Tuple[List[Player], List[Player]]:
        """
        Process round results
        
        Returns:
            Tuple of (eliminated_players, damaged_players)
        """
        if self.state.is_intermission_state:
            raise InvalidGameStateError("Cannot process results during intermission")
        
        # Validate selections
        losers: List[Player] = []
        for table_idx, player_name in selections.items():
            if not player_name or player_name == "SKIP":
                continue
            
            table = self.state.current_tables[table_idx]
            player = next((p for p in table if p.name == player_name), None)
            if player:
                losers.append(player)
        
        if not losers:
            raise InvalidGameStateError("No losers selected")
        
        # Apply damage
        eliminated: List[Player] = []
        damaged: List[Player] = []
        events: List[str] = []
        
        limit = self.state.config_val if self.state.game_mode == GameMode.ASCENDING else 0
        
        for player in losers:
            was_eliminated, message = player.take_hit(
                self.state.round_number,
                self.state.game_mode.value,
                limit,
                self.state.life_label,
                self.translator
            )
            events.append(message)
            
            if was_eliminated:
                eliminated.append(player)
                self.state.notify_observers(EventType.PLAYER_ELIMINATED, player)
            else:
                damaged.append(player)
                self.state.notify_observers(EventType.LIFE_CHANGED, player)
        
        # Update state
        self.state.round_events = events
        self.state.match_history.append({
            "round": self.state.round_number,
            "events": events,
            "eliminated": [p.name for p in eliminated],
            "damaged": [p.name for p in damaged]
        })
        
        self.state.is_intermission_state = True
        
        return eliminated, damaged
    
    def start_next_round(self) -> None:
        """Start the next round"""
        if not self.state.is_intermission_state:
            raise InvalidGameStateError("Not in intermission state")
        
        self._prepare_next_round()
    
    @lru_cache(maxsize=32)
    def get_leaderboard(self) -> List[Player]:
        """Get cached leaderboard"""
        return self.state.get_leaderboard()
    
    def invalidate_cache(self) -> None:
        """Invalidate service caches"""
        self.get_leaderboard.cache_clear()
    
    # Player operations
    def update_player_life(self, player_name: str, new_life: int) -> Player:
        """Update a player's life"""
        player = self.state.get_player_by_name(player_name)
        if not player:
            raise PlayerNotFoundError(player_name)
        
        old_life = player.life
        player.life = new_life
        
        # Update active status based on game mode
        limit = self.state.config_val if self.state.game_mode == GameMode.ASCENDING else 0
        if self.state.game_mode == GameMode.DESCENDING:
            player.is_active = (new_life > 0)
        else:
            player.is_active = (new_life < limit)
        
        if not player.is_active and player.eliminated_round == 0:
            player.eliminated_round = self.state.round_number
        
        # Invalidate cache
        self.invalidate_cache()
        self.state.notify_observers(EventType.LIFE_CHANGED, {
            "player": player,
            "old_life": old_life,
            "new_life": new_life
        })
        
        return player
    
    def get_recommended_life_for_late_join(self) -> int:
        """Get recommended life for late join"""
        active_players = self.state.get_active_players()
        if not active_players:
            return self.state.config_val if self.state.game_mode == GameMode.DESCENDING else 0
        
        if self.state.game_mode == GameMode.DESCENDING:
            return min(p.life for p in active_players)
        else:  # ASCENDING
            return max(p.life for p in active_players)