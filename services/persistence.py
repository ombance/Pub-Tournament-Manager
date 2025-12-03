"""
Persistence service for saving and loading tournaments
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import yaml

from models.tournament_state import TournamentState
from models.exceptions import SaveError, LoadError
from utils.constants import CONST


class TournamentRepository:
    """Handles saving and loading tournament data"""
    
    def __init__(self, save_dir: str = "saves"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self.backup_dir = self.save_dir / "backups"
        self.backup_dir.mkdir(exist_ok=True)
    
    def save_tournament(self, state: TournamentState, filename: str = None, 
                       is_autosave: bool = False) -> Path:
        """
        Save tournament state to file
        
        Args:
            state: Tournament state to save
            filename: Custom filename (optional)
            is_autosave: Whether this is an autosave
            
        Returns:
            Path to saved file
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                prefix = "autosave_" if is_autosave else "tournament_"
                filename = f"{prefix}{timestamp}.json"
            
            save_path = self.save_dir / filename
            
            # Prepare data
            data = {
                "metadata": {
                    "version": CONST.APP_VERSION,
                    "saved_at": datetime.now().isoformat(),
                    "app_name": CONST.APP_NAME,
                    "is_autosave": is_autosave
                },
                "state": state.to_dict(),
                "schema_version": 1
            }
            
            # Save JSON
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Create text log
            self._create_text_log(state, save_path)
            
            # Create backup (keep last 10)
            if not is_autosave:
                self._create_backup(save_path)
            
            return save_path
            
        except Exception as e:
            raise SaveError(f"Failed to save tournament: {str(e)}") from e
    
    def load_tournament(self, filepath: Path) -> Tuple[TournamentState, Dict[str, Any]]:
        """
        Load tournament state from file
        
        Returns:
            Tuple of (TournamentState, metadata)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check schema version and migrate if needed
            schema_version = data.get("schema_version", 0)
            if schema_version < 1:
                data = self._migrate_schema(data)
            
            # Create state
            state = TournamentState.from_dict(data["state"])
            metadata = data.get("metadata", {})
            
            return state, metadata
            
        except Exception as e:
            raise LoadError(f"Failed to load tournament: {str(e)}") from e
    
    def _create_text_log(self, state: TournamentState, json_path: Path) -> None:
        """Create human-readable text log"""
        txt_path = json_path.with_suffix('.txt')
        
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(f"{CONST.APP_NAME} Tournament Log\n")
            f.write("=" * 50 + "\n\n")
            
            # Tournament info
            f.write(f"Tournament Round: {state.round_number}\n")
            f.write(f"Game Mode: {state.game_mode.value}\n")
            f.write(f"Life Label: {state.life_label}\n\n")
            
            # Match history
            if state.match_history:
                f.write("MATCH HISTORY\n")
                f.write("-" * 30 + "\n")
                for entry in state.match_history:
                    f.write(f"\nROUND {entry['round']}\n")
                    for event in entry.get('events', []):
                        f.write(f"  • {event}\n")
            else:
                f.write("No rounds played yet.\n\n")
            
            # Current standings
            f.write("\nCURRENT STANDINGS\n")
            f.write("-" * 30 + "\n")
            leaderboard = state.get_leaderboard()
            for idx, player in enumerate(leaderboard, 1):
                status = f"{player.life} {state.life_label}" if player.is_active else f"OUT (Rd {player.eliminated_round})"
                f.write(f"{idx:3d}. {player.avatar} {player.name:20s} - {status}\n")
            
            # Current tables
            if state.current_tables:
                f.write("\nCURRENT TABLES\n")
                f.write("-" * 30 + "\n")
                for i, table in enumerate(state.current_tables, 1):
                    f.write(f"\nTable {i}:\n")
                    for player in table:
                        f.write(f"  • {player.avatar} {player.name} ({player.life})\n")
    
    def _create_backup(self, save_path: Path) -> None:
        """Create backup of save file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{timestamp}_{save_path.name}"
        backup_path = self.backup_dir / backup_name
        
        import shutil
        shutil.copy2(save_path, backup_path)
        
        # Keep only last 10 backups
        backups = sorted(self.backup_dir.glob("backup_*.json"))
        if len(backups) > 10:
            for old_backup in backups[:-10]:
                old_backup.unlink()
    
    def _migrate_schema(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate old schema versions to current"""
        schema_version = data.get("schema_version", 0)
        
        if schema_version == 0:
            # Convert from old format
            old_state = data.get("state", {})
            new_state = {
                "players": old_state.get("players", []),
                "round_number": old_state.get("round", 0),
                "config_val": old_state.get("config_val", 3),
                "max_table_size": old_state.get("max_table_size", 6),
                "max_tables_limit": old_state.get("max_tables_limit", 100),
                "life_label": old_state.get("life_label", "Life"),
                "game_mode": old_state.get("mode", "desc"),
                "round_events": old_state.get("round_events", []),
                "match_history": old_state.get("match_history", []),
                "is_intermission_state": old_state.get("intermission", False),
                "current_tables": old_state.get("current_tables", [])
            }
            
            data["state"] = new_state
            data["schema_version"] = 1
        
        return data
    
    def list_saves(self) -> List[Dict[str, Any]]:
        """List all saved tournaments"""
        saves = []
        
        for save_file in self.save_dir.glob("*.json"):
            if save_file.name.startswith("autosave_"):
                continue
                
            try:
                with open(save_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f).get("metadata", {})
                
                saves.append({
                    "path": save_file,
                    "name": save_file.stem,
                    "saved_at": metadata.get("saved_at", ""),
                    "round": metadata.get("state", {}).get("round_number", 0),
                    "players": len(metadata.get("state", {}).get("players", []))
                })
            except:
                continue
        
        # Sort by save time (newest first)
        saves.sort(key=lambda x: x.get("saved_at", ""), reverse=True)
        
        return saves
    
    def cleanup_old_autosaves(self, max_age_days: int = 7) -> None:
        """Clean up old autosave files"""
        cutoff_time = datetime.now().timestamp() - (max_age_days * 24 * 60 * 60)
        
        for autosave in self.save_dir.glob("autosave_*.json"):
            if autosave.stat().st_mtime < cutoff_time:
                try:
                    # Also delete corresponding .txt file
                    txt_file = autosave.with_suffix('.txt')
                    if txt_file.exists():
                        txt_file.unlink()
                    autosave.unlink()
                except:
                    pass