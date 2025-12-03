"""
Internationalization system for the Tournament Manager
"""
import json
from pathlib import Path
from typing import Dict, Any, Optional
from utils.constants import CONST


class Translator:
    """Handles translations and language management"""
    
    def __init__(self, default_lang: str = "de"):
        self._current_lang = default_lang
        self._translations: Dict[str, Dict[str, str]] = {}
        self._observers = []
        
        self._load_translations()
    
    def _load_translations(self) -> None:
        """Load translations from JSON files"""
        lang_dir = Path(__file__).parent / "lang"
        
        if not lang_dir.exists():
            # Create default language files
            self._create_default_translations(lang_dir)
        
        for lang_file in lang_dir.glob("*.json"):
            lang_code = lang_file.stem
            try:
                with open(lang_file, 'r', encoding='utf-8') as f:
                    self._translations[lang_code] = json.load(f)
            except Exception as e:
                print(f"Error loading language file {lang_file}: {e}")
    
    def _create_default_translations(self, lang_dir: Path) -> None:
        """Create default translation files"""
        lang_dir.mkdir(parents=True, exist_ok=True)
        
        # German translations
        de_translations = {
            "tab_setup": "  Setup  ",
            "tab_game": "  Spielsteuerung  ",
            "tab_settings": "  Einstellungen  ",
            "tab_leaderboard": "  Rangliste  ",
            "menu_file": "Datei",
            "menu_new": "Neues Turnier",
            "menu_save": "Speichern",
            "menu_load": "Laden",
            "menu_autosave": "Automatisch Speichern",
            "menu_exit": "Beenden",
            "menu_view": "Ansicht",
            "menu_open_pres": "Präsentationsansicht öffnen",
            "config": "Konfiguration",
            "mode": "Spielmodus:",
            "mode_desc": "Standard (Voll -> 0)",
            "mode_asc": "Rückwärts (0 -> Limit)",
            "start_val_desc": "Start-Leben:",
            "start_val_asc": "Limit (Tod bei):",
            "max_per_table": "Max. Spieler/Tisch:",
            "max_tables": "Max. Tische:",
            "avatar": "Avatar:",
            "name": "Name:",
            "btn_add": "Spieler hinzufügen",
            "reg_players": "Registrierte Spieler",
            "btn_start": "TURNIER STARTEN",
            "btn_restart": "NEUES TURNIER STARTEN",
            "lbl_not_started": "Turnier nicht gestartet",
            "btn_add_late": "+ Später Beitritt",
            "btn_reroll": "🔄 Neu mischen",
            "btn_confirm": "RUNDENERGEBNISSE BESTÄTIGEN",
            "btn_show_next": "▶ NÄCHSTE RUNDE STARTEN", 
            "btn_edit_life": "Leben bearbeiten",
            "layout_settings": "Ansicht-Layout Einstellungen",
            "custom_life_name": "Benutzerdefinierter Name (Leben/Punkte):",
            "game_grid": "Gitterbreite Spielsteuerung:",
            "pres_grid": "Gitterbreite Präsentation:",
            "pres_ratio": "Breitenverhältnis Präsentations-Rangliste:",
            "pres_monitor": "View Fenster Monitor (Position):",
            "scroll_speeds": "Auto-Scroll Geschwindigkeiten",
            "speed_table": "Tisch Scroll-Tempo:",
            "speed_board": "Rangliste Scroll-Tempo:",
            "speed_ticker": "Ticker Scroll-Tempo:",
            "language": "Sprache / Language:",
            "ready": "Bereit.",
            "autosave_on": "Autosave AN:",
            "autosave_off": "Autosave AUS",
            "autosave_cancel": "Autosave abgebrochen.",
            "msg_new_title": "Neues Turnier",
            "msg_new_body": "Aktuelles Turnier verwerfen und neu starten?",
            "msg_remove_title": "Entfernen",
            "msg_remove_body": "Entfernen?",
            "msg_error": "Fehler",
            "msg_need_players": "Mindestens 2 Spieler benötigt!",
            "msg_exists": "Name existiert bereits!",
            "msg_missing": "Bitte Verlierer auswählen.",
            "msg_confirm": "Bestätigen?",
            "msg_start_next": "Nächste Runde starten?",
            "msg_out": "Ausgeschieden:",
            "msg_saved": "Gespeichert unter",
            "msg_loaded": "Geladen.",
            "header_waiting": "Warten auf Start...",
            "header_finished": "TURNIER BEENDET",
            "header_round": "RUNDE",
            "header_results": "RUNDEN ERGEBNISSE",
            "title_elim": "ELIMINIERT",
            "title_dmg": "LEBEN VERLOREN",
            "winner": "GEWINNER:",
            "table": "TISCH",
            "alive": "Im Spiel",
            "dead": "Aus",
            "rd": "Rd",
            "eliminated": "wurde ELIMINIERT!",
            "lost_a": "verlor ein(e)",
            "gained_a": "gewann ein(e)",
            "warn_autosave_title": "Autosave Warnung",
            "warn_autosave_body": "Autosave ist NICHT aktiviert.\nEmpfohlen: Jetzt aktivieren?",
            "skip_opt": "Keine Auswahl / Skip",
            "late_join_title": "Später Beitritt",
            "late_join_msg": "Start-Leben für {player_name}?\n(Empfohlen min: {min_life})"
        }
        
        # English translations
        en_translations = {
            "tab_setup": "  Setup  ",
            "tab_game": "  Game Control  ",
            "tab_settings": "  Settings  ",
            "tab_leaderboard": "  Leaderboard  ",
            "menu_file": "File",
            "menu_new": "New Tournament",
            "menu_save": "Save",
            "menu_load": "Load",
            "menu_autosave": "Autosave Mode",
            "menu_exit": "Exit",
            "menu_view": "View",
            "menu_open_pres": "Open Presenter View",
            "config": "Configuration",
            "mode": "Game Mode:",
            "mode_desc": "Standard (Full -> 0)",
            "mode_asc": "Reverse (0 -> Limit)",
            "start_val_desc": "Starting Life:",
            "start_val_asc": "Limit (Death at):",
            "max_per_table": "Max Players/Table:",
            "max_tables": "Max Tables:",
            "avatar": "Avatar:",
            "name": "Name:",
            "btn_add": "Add Player",
            "reg_players": "Registered Players",
            "btn_start": "START TOURNAMENT",
            "btn_restart": "START NEW TOURNAMENT",
            "lbl_not_started": "Not Started",
            "btn_add_late": "+ Add Player (Late)",
            "btn_reroll": "🔄 Reroll Tables",
            "btn_confirm": "CONFIRM ROUND RESULTS",
            "btn_show_next": "▶ START NEXT ROUND",
            "btn_edit_life": "Edit Life",
            "layout_settings": "View Layout Settings",
            "custom_life_name": "Custom Name (Life/Points):",
            "game_grid": "Game Control Grid Width:",
            "pres_grid": "Presenter Grid Width:",
            "pres_ratio": "Presenter Board Width Ratio:",
            "pres_monitor": "View Window Monitor (Position):",
            "scroll_speeds": "Auto-Scroll Speeds",
            "speed_table": "Table Scroll Speed:",
            "speed_board": "Board Scroll Speed:",
            "speed_ticker": "Ticker Scroll Speed:",
            "language": "Language / Sprache:",
            "ready": "Ready.",
            "autosave_on": "Autosave ON:",
            "autosave_off": "Autosave OFF",
            "autosave_cancel": "Autosave cancelled.",
            "msg_new_title": "New Tournament",
            "msg_new_body": "Discard current tournament and start over?",
            "msg_remove_title": "Remove Player",
            "msg_remove_body": "Remove?",
            "msg_error": "Error",
            "msg_need_players": "Need at least 2 players!",
            "msg_exists": "Player exists!",
            "msg_missing": "Select losers.",
            "msg_confirm": "Submit results?",
            "msg_start_next": "Start next round?",
            "msg_out": "Eliminated:",
            "msg_saved": "Saved to",
            "msg_loaded": "Loaded.",
            "header_waiting": "Waiting for start...",
            "header_finished": "TOURNAMENT FINISHED",
            "header_round": "ROUND",
            "header_results": "ROUND RESULTS",
            "title_elim": "ELIMINATED",
            "title_dmg": "LOST LIFE",
            "winner": "WINNER:",
            "table": "TABLE",
            "alive": "Playing",
            "dead": "Out",
            "rd": "Rd",
            "eliminated": "was ELIMINATED!",
            "lost_a": "lost a",
            "gained_a": "gained a",
            "warn_autosave_title": "Autosave Warning",
            "warn_autosave_body": "Autosave is NOT active.\nEnable now?",
            "skip_opt": "No Selection / Skip",
            "late_join_title": "Late Join",
            "late_join_msg": "Starting life for {player_name}?\n(Recommended min: {min_life})"
        }
        
        # Save default translations
        with open(lang_dir / "de.json", 'w', encoding='utf-8') as f:
            json.dump(de_translations, f, ensure_ascii=False, indent=2)
        
        with open(lang_dir / "en.json", 'w', encoding='utf-8') as f:
            json.dump(en_translations, f, ensure_ascii=False, indent=2)
        
        # Load them
        self._translations["de"] = de_translations
        self._translations["en"] = en_translations
    
    def add_observer(self, observer) -> None:
        """Add observer for language changes"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def remove_observer(self, observer) -> None:
        """Remove observer"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def _notify_observers(self) -> None:
        """Notify all observers of language change"""
        for observer in self._observers:
            try:
                observer(self._current_lang)
            except:
                pass
    
    def set_language(self, lang_code: str) -> None:
        """Change current language"""
        if lang_code in self._translations:
            self._current_lang = lang_code
            self._notify_observers()
    
    def get(self, key: str, **kwargs) -> str:
        """
        Get translated string
        
        Args:
            key: Translation key
            **kwargs: Formatting arguments
            
        Returns:
            Translated string with formatting applied
        """
        translation = self._translations.get(self._current_lang, {}).get(key, key)
        
        try:
            if kwargs:
                return translation.format(**kwargs)
            return translation
        except (KeyError, ValueError):
            # Return translation as-is if formatting fails
            return translation
    
    def get_available_languages(self) -> Dict[str, str]:
        """Get available languages with display names"""
        return {
            "de": "Deutsch",
            "en": "English"
        }
    
    @property
    def current_language(self) -> str:
        """Get current language code"""
        return self._current_lang
    
    @property
    def current_language_name(self) -> str:
        """Get current language display name"""
        languages = self.get_available_languages()
        return languages.get(self._current_lang, self._current_lang)