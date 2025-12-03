"""
Pub Tournament Manager - Main Application
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog, Menu
import os
from pathlib import Path
from typing import Optional, Dict

from models.tournament_state import TournamentState
from models.exceptions import TournamentError
from services.tournament_service import TournamentService
from services.persistence import TournamentRepository
from i18n.translator import Translator
from utils.constants import CONST, EventType
from utils.event_dispatcher import EventDispatcher
from views.widgets import WidgetFactory
from views.setup_view import SetupView
from views.game_view import GameView
from views.settings_view import SettingsView
from views.standings_view import StandingsView
from views.presenter_view import PresenterView


class KattmannApp:
    """Main application controller"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{CONST.APP_NAME} v{CONST.APP_VERSION}")
        self.root.geometry("1100x900")
        self.root.configure(bg=CONST.COLOR_BG)
        
        # Initialize components
        self.dispatcher = EventDispatcher()
        self.translator = Translator(default_lang="de")
        self.repository = TournamentRepository()
        self.state = TournamentState()
        self.service = TournamentService(self.state, self.translator)
        
        # Setup widget factory
        self.style = ttk.Style()
        self.widget_factory = WidgetFactory(self.style)
        
        # UI State
        self.presenter_window: Optional[PresenterView] = None
        self.autosave_var = tk.BooleanVar(value=False)
        self.autosave_path: Optional[Path] = None
        
        # Views
        self.setup_view: Optional[SetupView] = None
        self.game_view: Optional[GameView] = None
        self.settings_view: Optional[SettingsView] = None
        self.standings_view: Optional[StandingsView] = None
        
        # Variables
        self._init_variables()
        
        # Load settings
        self._load_app_settings()
        
        # Setup observers
        self._setup_observers()
        
        # Build UI
        self._build_ui()
        
        # Setup close handler
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _init_variables(self):
        """Initialize tkinter variables"""
        # Configuration
        self.config_val_var = tk.IntVar(value=CONST.DEFAULT_START_LIVES)
        self.table_size_var = tk.IntVar(value=CONST.DEFAULT_MAX_TABLE_SIZE)
        self.max_tables_var = tk.IntVar(value=CONST.DEFAULT_MAX_TABLES)
        self.mode_var = tk.StringVar(value=CONST.DEFAULT_GAME_MODE)
        
        # Layout
        self.game_cols_var = tk.IntVar(value=CONST.DEFAULT_GAME_COLS)
        self.pres_cols_var = tk.IntVar(value=CONST.DEFAULT_PRES_COLS)
        self.pres_board_width_var = tk.DoubleVar(value=CONST.DEFAULT_PRES_RATIO)
        self.life_label_var = tk.StringVar(value="Leben")
        
        # Speeds
        self.speed_table_var = tk.IntVar(value=CONST.DEFAULT_SCROLL_SPEEDS[0])
        self.speed_board_var = tk.IntVar(value=CONST.DEFAULT_SCROLL_SPEEDS[1])
        self.speed_ticker_var = tk.IntVar(value=CONST.DEFAULT_SCROLL_SPEEDS[2])
        
        # Language
        self.lang_var = tk.StringVar(value="Deutsch")
        
        # Status
        self.status_var = tk.StringVar(value=self.translator.get("ready"))
    
    def _load_app_settings(self):
        """Load application settings"""
        config_file = Path(CONST.CONFIG_FILE)
        
        if config_file.exists():
            try:
                import json
                with open(config_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                # Language
                lang_code = settings.get("lang_code", "de")
                self.translator.set_language(lang_code)
                self.lang_var.set("Deutsch" if lang_code == "de" else "English")
                
                # Layout
                self.game_cols_var.set(settings.get("game_cols", CONST.DEFAULT_GAME_COLS))
                self.pres_cols_var.set(settings.get("pres_cols", CONST.DEFAULT_PRES_COLS))
                self.pres_board_width_var.set(settings.get("pres_ratio", CONST.DEFAULT_PRES_RATIO))
                self.life_label_var.set(settings.get("life_label", "Leben"))
                
                # Speeds
                speeds = settings.get("speeds", CONST.DEFAULT_SCROLL_SPEEDS)
                self.speed_table_var.set(speeds[0])
                self.speed_board_var.set(speeds[1])
                self.speed_ticker_var.set(speeds[2])
                
                # Game settings
                self.mode_var.set(settings.get("mode", CONST.DEFAULT_GAME_MODE))
                self.config_val_var.set(settings.get("start_val", CONST.DEFAULT_START_LIVES))
                self.table_size_var.set(settings.get("max_table_size", CONST.DEFAULT_MAX_TABLE_SIZE))
                self.max_tables_var.set(settings.get("max_tables", CONST.DEFAULT_MAX_TABLES))
                
            except Exception as e:
                print(f"Error loading settings: {e}")
    
    def _save_app_settings(self):
        """Save application settings"""
        settings = {
            "lang_code": self.translator.current_language,
            "game_cols": self.game_cols_var.get(),
            "pres_cols": self.pres_cols_var.get(),
            "pres_ratio": self.pres_board_width_var.get(),
            "life_label": self.life_label_var.get(),
            "speeds": [
                self.speed_table_var.get(),
                self.speed_board_var.get(),
                self.speed_ticker_var.get()
            ],
            "mode": self.mode_var.get(),
            "start_val": self.config_val_var.get(),
            "max_table_size": self.table_size_var.get(),
            "max_tables": self.max_tables_var.get()
        }
        
        try:
            import json
            with open(CONST.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving settings: {e}")
    
    def _setup_observers(self):
        """Setup state observers"""
        self.state.add_observer(self._on_state_changed)
        self.translator.add_observer(self._on_language_changed)
        
        # Trace variable changes
        self.life_label_var.trace_add("write", self._on_layout_change)
        self.lang_var.trace_add("write", self._on_language_var_changed)
        self.table_size_var.trace_add("write", self._on_table_size_change)
    
    def _on_state_changed(self, event_type: EventType, data):
        """Handle state changes"""
        if event_type == EventType.PLAYER_ADDED:
            self._refresh_views()
        
        elif event_type == EventType.PLAYER_REMOVED:
            self._refresh_views()
        
        elif event_type == EventType.TOURNAMENT_STARTED:
            self._on_tournament_started()
        
        elif event_type == EventType.ROUND_STARTED:
            self._on_round_started(data)
        
        elif event_type == EventType.ROUND_COMPLETED:
            self._on_round_completed(data)
        
        elif event_type == EventType.PLAYER_ELIMINATED:
            self._refresh_views()
        
        elif event_type == EventType.LIFE_CHANGED:
            self._refresh_views()
    
    def _on_language_changed(self, lang_code: str):
        """Handle language change"""
        # Update language var
        self.lang_var.set("Deutsch" if lang_code == "de" else "English")
        
        # Update menu
        self._build_menu()
        
        # Update status
        self.status_var.set(self.translator.get("ready"))
        
        # Notify views
        self.dispatcher.emit(EventType.LANGUAGE_CHANGED, lang_code)
    
    def _on_language_var_changed(self, *args):
        """Handle language variable change"""
        lang_map = {"Deutsch": "de", "English": "en"}
        selected = self.lang_var.get()
        if selected in lang_map:
            self.translator.set_language(lang_map[selected])
    
    def _on_layout_change(self, *args):
        """Handle layout changes"""
        self.state.life_label = self.life_label_var.get()
        self.dispatcher.emit(EventType.UI_UPDATE_REQUESTED)
    
    def _on_speed_change(self, *args):
        """Handle speed changes"""
        if self.presenter_window:
            self.presenter_window.update_speeds(
                self.speed_table_var.get(),
                self.speed_board_var.get(),
                self.speed_ticker_var.get()
            )
    
    def _on_table_size_change(self, *args):
        """Handle table size change"""
        if self.state.is_intermission_state and self.state.round_number > 0:
            self.state.max_table_size = self.table_size_var.get()
            self.state.generate_tables()
            self._refresh_views()
    
    def _build_ui(self):
        """Build main UI"""
        # Build menu
        self._build_menu()
        
        # Main container
        main_container = ttk.Frame(self.root, padding=20)
        main_container.pack(expand=True, fill='both')
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(expand=True, fill='both')
        
        # Create tab frames
        self.tab_setup = ttk.Frame(self.notebook, style="Card.TFrame")
        self.tab_game = ttk.Frame(self.notebook, style="Card.TFrame")
        self.tab_settings = ttk.Frame(self.notebook, style="Card.TFrame")
        self.tab_standings = ttk.Frame(self.notebook, style="Card.TFrame")
        
        # Add tabs
        self.notebook.add(self.tab_setup, text=self.translator.get("tab_setup"))
        self.notebook.add(self.tab_game, text=self.translator.get("tab_game"))
        self.notebook.add(self.tab_settings, text=self.translator.get("tab_settings"))
        self.notebook.add(self.tab_standings, text=self.translator.get("tab_leaderboard"))
        
        # Create views
        self._create_views()
        
        # Status bar
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bd=0,
            bg="#ecf0f1",
            fg=CONST.COLOR_TEXT_LIGHT,
            font=("Segoe UI", 9),
            anchor=tk.W,
            padx=10,
            pady=5
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _build_menu(self):
        """Build application menu"""
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label=self.translator.get("menu_file"), menu=file_menu)
        
        file_menu.add_command(
            label=self.translator.get("menu_new"),
            command=self._new_tournament
        )
        file_menu.add_separator()
        file_menu.add_command(
            label=self.translator.get("menu_save"),
            command=self._save_game
        )
        file_menu.add_command(
            label=self.translator.get("menu_load"),
            command=self._load_game
        )
        file_menu.add_checkbutton(
            label=self.translator.get("menu_autosave"),
            variable=self.autosave_var,
            command=self._toggle_autosave
        )
        file_menu.add_separator()
        file_menu.add_command(
            label=self.translator.get("menu_exit"),
            command=self._on_close
        )
        
        # View menu
        view_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label=self.translator.get("menu_view"), menu=view_menu)
        
        view_menu.add_command(
            label=self.translator.get("menu_open_pres"),
            command=self._open_presenter
        )
    
    def _create_views(self):
        """Create tab views"""
        # Setup view
        self.setup_view = SetupView(
            self.tab_setup,
            self.dispatcher,
            self.translator,
            self.widget_factory,
            on_add_player=self._add_player,
            on_remove_player=self._remove_player,
            on_start_tournament=self._start_tournament,
            on_config_change=self._update_config_labels
        )
        
        # Connect variables
        self.setup_view.mode_var = self.mode_var
        self.setup_view.config_val_var = self.config_val_var
        self.setup_view.table_size_var = self.table_size_var
        self.setup_view.max_tables_var = self.max_tables_var
        
        # Game view
        self.game_view = GameView(
            self.tab_game,
            self.dispatcher,
            self.translator,
            self.widget_factory,
            on_process_round=self._process_round,
            on_start_next_round=self._start_next_round,
            on_add_late_player=self._add_late_player,
            on_reroll_tables=self._reroll_tables
        )
        
        # Connect variables
        self.game_view.table_size_var = self.table_size_var
        
        # Settings view
        self.settings_view = SettingsView(
            self.tab_settings,
            self.dispatcher,
            self.translator,
            self.widget_factory,
            on_layout_change=self._on_layout_change,
            on_speed_change=self._on_speed_change,
            on_language_change=self.translator.set_language
        )
        
        # Connect variables
        self.settings_view.game_cols_var = self.game_cols_var
        self.settings_view.pres_cols_var = self.pres_cols_var
        self.settings_view.pres_board_width_var = self.pres_board_width_var
        self.settings_view.life_label_var = self.life_label_var
        self.settings_view.speed_table_var = self.speed_table_var
        self.settings_view.speed_board_var = self.speed_board_var
        self.settings_view.speed_ticker_var = self.speed_ticker_var
        self.settings_view.lang_var = self.lang_var
        
        # Standings view
        self.standings_view = StandingsView(
            self.tab_standings,
            self.dispatcher,
            self.translator,
            self.widget_factory,
            on_edit_life=self._edit_player_life
        )
        
        # Initial update
        self._refresh_views()
        
        # Update config labels
        self._update_config_labels()
    
    def _refresh_views(self):
        """Refresh all views"""
        # Update setup view
        if self.setup_view:
            self.setup_view.players = self.state.players
            self.setup_view.refresh()
            
            # Update start button
            is_running = self.state.round_number > 0
            self.setup_view.update_start_button(is_running)
        
        # Update game view
        if self.game_view:
            self.game_view.update_tables(self.state.current_tables, self.state.life_label)
            self.game_view.update_round_info(
                self.state.round_number,
                len(self.state.get_active_players())
            )
            self.game_view.set_intermission_state(self.state.is_intermission_state)
        
        # Update standings view
        if self.standings_view:
            self.standings_view.update_standings(
                self.state.get_leaderboard(),
                self.state.life_label
            )
        
        # Update presenter
        self._update_presenter()
    
    def _update_config_labels(self):
        """Update configuration labels"""
        if self.setup_view:
            self.setup_view.set_game_mode(self.mode_var.get())
    
    def _add_player(self, name: str, avatar: str):
        """Add a new player"""
        try:
            player = self.service.add_player(name, avatar)
            self.status_var.set(f"Added player: {name}")
            return player
        except Exception as e:
            messagebox.showwarning(
                self.translator.get("msg_error"),
                str(e)
            )
            return None
    
    def _remove_player(self, player):
        """Remove a player"""
        self.service.remove_player(player.name)
        self.status_var.set(f"Removed player: {player.name}")
    
    def _start_tournament(self):
        """Start the tournament"""
        # Update state with current configuration
        self.state.game_mode = self.mode_var.get()
        self.state.config_val = self.config_val_var.get()
        self.state.max_table_size = self.table_size_var.get()
        self.state.max_tables_limit = self.max_tables_var.get()
        self.state.life_label = self.life_label_var.get()
        
        try:
            self.service.start_tournament()
            self.status_var.set("Tournament started")
            
            # Ask about autosave
            if not self.autosave_var.get():
                if messagebox.askyesno(
                    self.translator.get("warn_autosave_title"),
                    self.translator.get("warn_autosave_body")
                ):
                    self.autosave_var.set(True)
                    self._toggle_autosave()
            
            # Open presenter
            self._open_presenter()
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _on_tournament_started(self):
        """Handle tournament started"""
        self._refresh_views()
    
    def _on_round_started(self, data):
        """Handle round started"""
        round_num = data.get("round", 0)
        active_players = data.get("active_players", 0)
        
        self.status_var.set(f"Round {round_num} started with {active_players} players")
        self._refresh_views()
        
        # Auto-save if enabled
        if self.autosave_var.get() and self.state.round_number > 1:
            self._perform_autosave()
    
    def _on_round_completed(self, data):
        """Handle round completed"""
        winner = data.get("winner")
        if winner:
            messagebox.showinfo(
                self.translator.get("winner"),
                f"{winner.name} wins the tournament!"
            )
            self.status_var.set(f"Tournament finished! Winner: {winner.name}")
        else:
            self.status_var.set("Round completed")
    
    def _process_round(self, selections: Dict[int, str]):
        """Process round results"""
        try:
            eliminated, damaged = self.service.process_round_results(selections)
            
            # Show intermission in presenter
            if self.presenter_window:
                self.presenter_window.show_intermission(
                    self.state.get_leaderboard(),
                    eliminated,
                    damaged,
                    self.state.life_label
                )
            
            # Update game view
            self.game_view.set_intermission_state(True)
            
            # Show eliminated players
            if eliminated:
                eliminated_names = "\n".join(p.name for p in eliminated)
                messagebox.showwarning(
                    self.translator.get("msg_out"),
                    eliminated_names
                )
            
            self.status_var.set("Round results processed")
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _start_next_round(self):
        """Start next round"""
        try:
            self.service.start_next_round()
            self.game_view.set_intermission_state(False)
            self.status_var.set("Next round started")
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _add_late_player(self):
        """Add a late player"""
        if self.state.round_number == 0:
            return
        
        # Get player name
        name = simpledialog.askstring(
            self.translator.get("btn_add_late"),
            self.translator.get("name")
        )
        
        if not name:
            return
        
        # Check if player exists
        if self.state.get_player_by_name(name):
            messagebox.showwarning(
                self.translator.get("msg_error"),
                self.translator.get("msg_exists")
            )
            return
        
        # Get recommended life
        recommended_life = self.service.get_recommended_life_for_late_join()
        
        # Ask for starting life
        life = simpledialog.askinteger(
            self.translator.get("late_join_title"),
            self.translator.get("late_join_msg", 
                               player_name=name, 
                               min_life=recommended_life),
            initialvalue=recommended_life
        )
        
        if life is None:
            return
        
        # Add player
        try:
            import random
            avatar = random.choice(CONST.AVATARS)
            self.service.add_late_player(name, avatar, life)
            
            messagebox.showinfo("Added", "Player added.")
            self.status_var.set(f"Added late player: {name}")
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _reroll_tables(self):
        """Reroll tables"""
        self.state.generate_tables()
        self._refresh_views()
        self.status_var.set("Tables rerolled")
    
    def _edit_player_life(self, player_name: str, new_life: int):
        """Edit player life"""
        try:
            self.service.update_player_life(player_name, new_life)
            self.status_var.set(f"Updated {player_name}'s life to {new_life}")
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _open_presenter(self):
        """Open presenter window"""
        if not self.presenter_window or not tk.Toplevel.winfo_exists(self.presenter_window):
            self.presenter_window = PresenterView(
                self.root,
                self.dispatcher,
                self.translator,
                self.widget_factory
            )
            
            # Update speeds
            self._on_speed_change()
            
            # Update view
            self._update_presenter()
        else:
            self.presenter_window.lift()
    
    def _update_presenter(self):
        """Update presenter window"""
        if self.presenter_window and tk.Toplevel.winfo_exists(self.presenter_window):
            # Update layout
            self.presenter_window.update_layout_weights(
                self.pres_board_width_var.get()
            )
            
            # Get selections from game view
            selections = []
            if self.game_view and self.game_view.selections:
                for var in self.game_view.selections.values():
                    value = var.get()
                    if value and value != "SKIP":
                        selections.append(value)
            
            # Update view
            self.presenter_window.update_view(
                tables=self.state.current_tables,
                players=self.state.get_leaderboard(),
                round_num=self.state.round_number,
                events=self.state.round_events,
                cols_count=self.pres_cols_var.get(),
                selections=selections,
                life_label=self.state.life_label,
                is_finished=(len(self.state.get_active_players()) <= 1)
            )
    
    def _toggle_autosave(self):
        """Toggle autosave"""
        if self.autosave_var.get():
            # Ask for save location
            path = filedialog.asksaveasfilename(
                title="Autosave",
                defaultextension=".json",
                filetypes=[("JSON", "*.json")]
            )
            
            if path:
                if path.lower().endswith(".json"):
                    path = path[:-5]
                
                self.autosave_path = Path(path)
                self.status_var.set(
                    f"{self.translator.get('autosave_on')} {self.autosave_path.name}"
                )
                
                # Save initial state
                self._perform_autosave()
                
            else:
                self.autosave_var.set(False)
                self.autosave_path = None
                self.status_var.set(self.translator.get("autosave_cancel"))
        
        else:
            self.autosave_path = None
            self.status_var.set(self.translator.get("autosave_off"))
    
    def _perform_autosave(self):
        """Perform autosave"""
        if self.autosave_var.get() and self.autosave_path:
            try:
                self.repository.save_tournament(
                    self.state,
                    filename=f"{self.autosave_path.name}_autosave.json",
                    is_autosave=True
                )
            except Exception as e:
                print(f"Autosave failed: {e}")
    
    def _save_game(self):
        """Save game"""
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")]
        )
        
        if not path:
            return
        
        try:
            save_path = self.repository.save_tournament(
                self.state,
                filename=Path(path).name
            )
            
            messagebox.showinfo(
                self.translator.get("menu_save"),
                f"{self.translator.get('msg_saved')}:\n{save_path}"
            )
            
            self.status_var.set(f"Saved to {save_path.name}")
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _load_game(self):
        """Load game"""
        path = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json")]
        )
        
        if not path:
            return
        
        try:
            # Load state
            loaded_state, metadata = self.repository.load_tournament(Path(path))
            
            # Update current state
            self.state = loaded_state
            self.service = TournamentService(self.state, self.translator)
            
            # Re-setup observers
            self.state.add_observer(self._on_state_changed)
            
            # Update configuration variables
            self.mode_var.set(self.state.game_mode.value)
            self.config_val_var.set(self.state.config_val)
            self.table_size_var.set(self.state.max_table_size)
            self.max_tables_var.set(self.state.max_tables_limit)
            self.life_label_var.set(self.state.life_label)
            
            # Refresh views
            self._refresh_views()
            self._update_config_labels()
            
            # Update game view state
            if self.game_view:
                self.game_view.set_intermission_state(self.state.is_intermission_state)
            
            # Open presenter
            self._open_presenter()
            
            messagebox.showinfo(
                self.translator.get("menu_load"),
                self.translator.get("msg_loaded")
            )
            
            self.status_var.set("Game loaded")
            
        except Exception as e:
            messagebox.showerror(
                self.translator.get("msg_error"),
                str(e)
            )
    
    def _new_tournament(self):
        """Start new tournament"""
        if not messagebox.askyesno(
            self.translator.get("msg_new_title"),
            self.translator.get("msg_new_body")
        ):
            return
        
        # Reset state
        self.state = TournamentState()
        self.service = TournamentService(self.state, self.translator)
        
        # Re-setup observers
        self.state.add_observer(self._on_state_changed)
        
        # Reset autosave
        self.autosave_var.set(False)
        self.autosave_path = None
        
        # Close presenter
        if self.presenter_window:
            self.presenter_window.destroy()
            self.presenter_window = None
        
        # Refresh views
        self._refresh_views()
        self._update_config_labels()
        
        self.status_var.set(self.translator.get("msg_new_title"))
    
    def _on_close(self):
        """Handle application close"""
        # Save settings
        self._save_app_settings()
        
        # Cleanup autosaves
        self.repository.cleanup_old_autosaves()
        
        # Close windows
        if self.presenter_window:
            self.presenter_window.destroy()
        
        # Close main window
        self.root.destroy()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = KattmannApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()