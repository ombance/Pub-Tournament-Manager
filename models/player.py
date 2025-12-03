"""
Player model for the Tournament Manager
"""
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
import uuid


@dataclass
class Player:
    """Represents a player in the tournament"""
    name: str
    life: int
    avatar: str = "🎲"
    is_active: bool = True
    eliminated_round: int = 0
    player_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def __post_init__(self):
        """Validate player after initialization"""
        if not self.name.strip():
            raise ValueError("Player name cannot be empty")
        if not self.avatar:
            raise ValueError("Player must have an avatar")
    
    def take_hit(self, current_round: int, mode: str, limit: int, 
                 life_label: str, translator) -> tuple[bool, str]:
        """
        Apply damage/healing to player based on game mode
        
        Returns:
            tuple[bool, str]: (was_eliminated, message)
        """
        was_eliminated = False
        message = ""
        
        if mode == 'desc':
            self.life -= 1
            msg_action = translator.get("lost_a")
            if self.life <= 0:
                was_eliminated = True
        else:  # mode == 'asc'
            self.life += 1
            msg_action = translator.get("gained_a")
            if self.life >= limit:
                was_eliminated = True
        
        if was_eliminated:
            self.is_active = False
            self.eliminated_round = current_round
            message = f"{self.avatar} {self.name} {translator.get('eliminated')}"
        else:
            message = f"{self.avatar} {self.name} {msg_action} {life_label} ({self.life})."
        
        return was_eliminated, message
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert player to dictionary for serialization"""
        return {
            "player_id": self.player_id,
            "name": self.name,
            "life": self.life,
            "avatar": self.avatar,
            "is_active": self.is_active,
            "eliminated_round": self.eliminated_round
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Player':
        """Create player from dictionary"""
        return cls(
            player_id=data.get("player_id", str(uuid.uuid4())),
            name=data["name"],
            life=data.get("life", data.get("bengel", 3)),
            avatar=data.get("avatar", "🎲"),
            is_active=data.get("is_active", True),
            eliminated_round=data.get("eliminated_round", 0)
        )
    
    def __eq__(self, other: object) -> bool:
        """Check if two players are equal (by ID)"""
        if not isinstance(other, Player):
            return False
        return self.player_id == other.player_id
    
    def __hash__(self) -> int:
        """Hash based on player ID"""
        return hash(self.player_id)