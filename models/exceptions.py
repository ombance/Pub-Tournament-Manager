"""
Custom exceptions for the Tournament Manager
"""

class TournamentError(Exception):
    """Base exception for tournament-related errors"""
    pass


class PlayerExistsError(TournamentError):
    """Raised when trying to add a player that already exists"""
    def __init__(self, player_name: str):
        super().__init__(f"Player '{player_name}' already exists")
        self.player_name = player_name


class InsufficientPlayersError(TournamentError):
    """Raised when there are not enough players for an operation"""
    def __init__(self, min_players: int = 2, actual: int = 0):
        super().__init__(f"Need at least {min_players} players, got {actual}")
        self.min_players = min_players
        self.actual = actual


class InvalidGameStateError(TournamentError):
    """Raised when the game is in an invalid state for an operation"""
    def __init__(self, message: str, current_state: str = None):
        super().__init__(message)
        self.current_state = current_state


class PlayerNotFoundError(TournamentError):
    """Raised when a player is not found"""
    def __init__(self, player_name: str):
        super().__init__(f"Player '{player_name}' not found")
        self.player_name = player_name


class ConfigurationError(TournamentError):
    """Raised when there's a configuration error"""
    pass


class SaveError(TournamentError):
    """Raised when saving fails"""
    pass


class LoadError(TournamentError):
    """Raised when loading fails"""
    pass


class ValidationError(TournamentError):
    """Raised when validation fails"""
    pass