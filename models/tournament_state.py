"""
Tournament state model with observer pattern
"""
from __future__ import annotations
from typing import List, Dict, Any, Optional, Callable, Set, Tuple
from dataclasses import dataclass, field
import random
import math
from models.player import Player
from models.exceptions import InsufficientPlayersError
from utils.constants import EventType, GameMode


@dataclass
class TournamentState:
    """Central state holder for the tournament with observer pattern"""
    
    # Core state
    players: List[Player] = field(default_factory=list)
    round_number: int = 0
    config_val: int = 3
    max_table_size: int = 6
    max_tables_limit: int = 100
    life_label: str = "Leben"
    game_mode: GameMode = GameMode.DESCENDING
    round_events: List[str] = field(default_factory=list)
    match_history: List[Dict[str, Any]] = field(default_factory=list)
    
    # UI state
    current_tables: List[List[Player]] = field(default_factory=list)
    selections: Dict[int, str] = field(default_factory=dict)
    is_intermission_state: bool = False
    
    # Observers
    _observers: List[Callable[[EventType, Any], None]] = field(default_factory=list)
    
    def add_observer(self, observer: Callable[[EventType, Any], None]) -> None:
        """Add an observer to be notified of state changes"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def remove_observer(self, observer: Callable[[EventType, Any], None]) -> None:
        """Remove an observer"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify_observers(self, event_type: EventType, data: Any = None) -> None:
        """Notify all observers of a state change"""
        for observer in self._observers:
            try:
                observer(event_type, data)
            except Exception as e:
                print(f"Error in observer for {event_type}: {e}")
    
    # Player management
    def add_player(self, name: str, avatar: str) -> Player:
        """Add a new player with default starting life"""
        start_life = self.config_val if self.game_mode == GameMode.DESCENDING else 0
        player = Player(name, start_life, avatar)
        self.players.append(player)
        self.notify_observers(EventType.PLAYER_ADDED, player)
        return player
    
    def add_player_custom(self, name: str, avatar: str, life: int) -> Player:
        """Add a player with custom starting life"""
        player = Player(name, life, avatar)
        
        # Set active status based on game mode
        limit = self.config_val if self.game_mode == GameMode.ASCENDING else 0
        if self.game_mode == GameMode.DESCENDING:
            player.is_active = (life > 0)
        else:
            player.is_active = (life < limit)
        
        self.players.append(player)
        self.notify_observers(EventType.PLAYER_ADDED, player)
        return player
    
    def remove_player(self, player: Player) -> None:
        """Remove a player from the tournament"""
        if player in self.players:
            self.players.remove(player)
            self.notify_observers(EventType.PLAYER_REMOVED, player)
    
    def get_player_by_name(self, name: str) -> Optional[Player]:
        """Find a player by name"""
        for player in self.players:
            if player.name == name:
                return player
        return None
    
    def get_player_by_id(self, player_id: str) -> Optional[Player]:
        """Find a player by ID"""
        for player in self.players:
            if player.player_id == player_id:
                return player
        return None
    
    # Game logic
    def get_active_players(self) -> List[Player]:
        """Get all active players"""
        return [p for p in self.players if p.is_active]
    
    def generate_tables(self) -> List[List[Player]]:
        """Generate tables for the current round"""
        active_players = self.get_active_players()
        count = len(active_players)
        
        if count < 2:
            return []
        
        # Shuffle players
        shuffled = active_players.copy()
        random.shuffle(shuffled)
        
        # Calculate number of tables
        num_tables = math.ceil(count / self.max_table_size)
        if num_tables > self.max_tables_limit:
            num_tables = self.max_tables_limit
        
        # Ensure each table has at least 2 players
        while num_tables > 1 and (count // num_tables) < 2:
            num_tables -= 1
        
        if num_tables < 1:
            num_tables = 1
        
        # Distribute players
        base_size = count // num_tables
        remainder = count % num_tables
        
        tables: List[List[Player]] = []
        start_index = 0
        
        for i in range(num_tables):
            table_size = base_size + (1 if i < remainder else 0)
            table = shuffled[start_index:start_index + table_size]
            tables.append(table)
            start_index += table_size
        
        self.current_tables = tables
        self.selections = {i: "" for i in range(len(tables))}
        
        return tables
    
    def get_leaderboard(self) -> List[Player]:
        """Get sorted leaderboard"""
        if self.game_mode == GameMode.DESCENDING:
            key = lambda p: (
                1 if p.is_active else 0,
                p.eliminated_round if not p.is_active else 9999,
                p.life
            )
        else:  # ASCENDING
            key = lambda p: (
                1 if p.is_active else 0,
                p.eliminated_round if not p.is_active else 9999,
                -p.life  # Negative for descending order
            )
        
        return sorted(self.players, key=key, reverse=True)
    
    def start_tournament(self) -> None:
        """Initialize tournament with current players"""
        if len(self.players) < 2:
            raise InsufficientPlayersError(actual=len(self.players))
        
        start_life = self.config_val if self.game_mode == GameMode.DESCENDING else 0
        for player in self.players:
            player.life = start_life
            player.is_active = True
            player.eliminated_round = 0
        
        self.round_number = 0
        self.round_events = []
        self.match_history = []
        self.is_intermission_state = False
        
        self.notify_observers(EventType.TOURNAMENT_STARTED)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary for serialization"""
        return {
            "players": [p.to_dict() for p in self.players],
            "round_number": self.round_number,
            "config_val": self.config_val,
            "max_table_size": self.max_table_size,
            "max_tables_limit": self.max_tables_limit,
            "life_label": self.life_label,
            "game_mode": self.game_mode.value,
            "round_events": self.round_events,
            "match_history": self.match_history,
            "is_intermission_state": self.is_intermission_state,
            "current_tables": [
                [p.player_id for p in table] 
                for table in self.current_tables
            ]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TournamentState':
        """Create state from dictionary"""
        # Create players first
        player_dict = {}
        players = []
        for player_data in data.get("players", []):
            player = Player.from_dict(player_data)
            player_dict[player.player_id] = player
            players.append(player)
        
        # Create state
        state = cls(
            players=players,
            round_number=data.get("round_number", 0),
            config_val=data.get("config_val", 3),
            max_table_size=data.get("max_table_size", 6),
            max_tables_limit=data.get("max_tables_limit", 100),
            life_label=data.get("life_label", "Leben"),
            game_mode=GameMode(data.get("game_mode", "desc")),
            round_events=data.get("round_events", []),
            match_history=data.get("match_history", []),
            is_intermission_state=data.get("is_intermission_state", False)
        )
        
        # Reconstruct tables
        current_tables = []
        for table_ids in data.get("current_tables", []):
            table = []
            for player_id in table_ids:
                if player_id in player_dict:
                    table.append(player_dict[player_id])
            if table:
                current_tables.append(table)
        
        state.current_tables = current_tables
        state.selections = {i: "" for i in range(len(current_tables))}
        
        return state