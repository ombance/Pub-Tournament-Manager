"""
Constants for the Tournament Manager
"""
from enum import Enum
from pathlib import Path
from typing import Tuple, List
import yaml


class GameMode(str, Enum):
    DESCENDING = "desc"
    ASCENDING = "asc"


class EventType(str, Enum):
    PLAYER_ADDED = "player_added"
    PLAYER_REMOVED = "player_removed"
    TOURNAMENT_STARTED = "tournament_started"
    ROUND_STARTED = "round_started"
    ROUND_COMPLETED = "round_completed"
    PLAYER_ELIMINATED = "player_eliminated"
    LIFE_CHANGED = "life_changed"
    LANGUAGE_CHANGED = "language_changed"
    SETTINGS_CHANGED = "settings_changed"


class ScrollDirection(int, Enum):
    UP = -1
    DOWN = 1


class Constants:
    """Load constants from config file"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self._load_config()
    
    def _load_config(self):
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            self._create_default_config()
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
    
    def _create_default_config(self):
        """Create default configuration if not exists"""
        default_config = {
            'app': {
                'name': 'Pub Tournament Manager',
                'version': '1.0.0',
                'config_file': 'kattmann_config.json'
            },
            'colors': {
                'background': '#f4f6f9',
                'card': '#ffffff',
                'primary': '#3498db',
                'success': '#2ecc71',
                'danger': '#e74c3c',
                'warning': '#f39c12',
                'text': '#2c3e50',
                'text_light': '#7f8c8d'
            },
            'fonts': {
                'main': ['Segoe UI', 11],
                'bold': ['Segoe UI', 11, 'bold'],
                'header': ['Segoe UI', 16, 'bold'],
                'emoji': ['Segoe UI Emoji', 11]
            },
            'avatars': [
                "🎲", "🦁", "💀", "👽", "🤖", "🤡", "🤠", "👺", "👻", "💩",
                "🦄", "🦖", "🍕", "🚀", "💎", "🐲", "🐳", "🎃", "💣", "⚡",
                "🎮", "🎱", "🎸", "🍄", "🍔"
            ],
            'defaults': {
                'start_lives': 3,
                'max_table_size': 6,
                'max_tables': 100,
                'game_mode': 'desc',
                'game_cols': 2,
                'pres_cols': 2,
                'pres_ratio': 0.35,
                'scroll_speed_table': 2,
                'scroll_speed_board': 2,
                'scroll_speed_ticker': 2
            }
        }
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(default_config, f, default_flow_style=False, allow_unicode=True)
        
        self.config = default_config
    
    @property
    def APP_NAME(self) -> str:
        return self.config['app']['name']
    
    @property
    def APP_VERSION(self) -> str:
        return self.config['app']['version']
    
    @property
    def CONFIG_FILE(self) -> str:
        return self.config['app']['config_file']
    
    @property
    def COLOR_BG(self) -> str:
        return self.config['colors']['background']
    
    @property
    def COLOR_CARD(self) -> str:
        return self.config['colors']['card']
    
    @property
    def COLOR_PRIMARY(self) -> str:
        return self.config['colors']['primary']
    
    @property
    def COLOR_SUCCESS(self) -> str:
        return self.config['colors']['success']
    
    @property
    def COLOR_DANGER(self) -> str:
        return self.config['colors']['danger']
    
    @property
    def COLOR_WARNING(self) -> str:
        return self.config['colors']['warning']
    
    @property
    def COLOR_TEXT(self) -> str:
        return self.config['colors']['text']
    
    @property
    def COLOR_TEXT_LIGHT(self) -> str:
        return self.config['colors']['text_light']
    
    @property
    def FONT_MAIN(self) -> Tuple[str, int]:
        return tuple(self.config['fonts']['main'])
    
    @property
    def FONT_BOLD(self) -> Tuple[str, int, str]:
        return tuple(self.config['fonts']['bold'])
    
    @property
    def FONT_HEADER(self) -> Tuple[str, int, str]:
        return tuple(self.config['fonts']['header'])
    
    @property
    def FONT_EMOJI(self) -> Tuple[str, int]:
        return tuple(self.config['fonts']['emoji'])
    
    @property
    def AVATARS(self) -> List[str]:
        return self.config['avatars']
    
    @property
    def DEFAULT_START_LIVES(self) -> int:
        return self.config['defaults']['start_lives']
    
    @property
    def DEFAULT_MAX_TABLE_SIZE(self) -> int:
        return self.config['defaults']['max_table_size']
    
    @property
    def DEFAULT_MAX_TABLES(self) -> int:
        return self.config['defaults']['max_tables']
    
    @property
    def DEFAULT_GAME_MODE(self) -> str:
        return self.config['defaults']['game_mode']
    
    @property
    def DEFAULT_GAME_COLS(self) -> int:
        return self.config['defaults']['game_cols']
    
    @property
    def DEFAULT_PRES_COLS(self) -> int:
        return self.config['defaults']['pres_cols']
    
    @property
    def DEFAULT_PRES_RATIO(self) -> float:
        return self.config['defaults']['pres_ratio']
    
    @property
    def DEFAULT_SCROLL_SPEEDS(self) -> Tuple[int, int, int]:
        return (
            self.config['defaults']['scroll_speed_table'],
            self.config['defaults']['scroll_speed_board'],
            self.config['defaults']['scroll_speed_ticker']
        )


# Global constants instance
CONST = Constants()