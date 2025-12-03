"""
Presenter window view
"""
import tkinter as tk
from tkinter import ttk, Menu
from typing import List, Optional

from models.player import Player
from views.base_view import BaseView
from utils.constants import CONST
from views.widgets import AutoScrollCanvas, ScrollingTicker


class PresenterView(BaseView):
    """Presenter window for display"""
    
    def __init__(self, parent, dispatcher, translator, widget_factory):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self.title("PTM View")
        self.geometry("1200x800")
        self.configure(bg="#2c3e50")
        
        # State
        self.is_frameless = False
        self.last_tables: Optional[List[List[Player]]] = None
        self.last_players: Optional[List[Player]] = None
        self.is_finished = False
        self.cols_count = 2
        self.current_selections: List[str] = []
        self.life_label = "Life"
        
        # Dragging
        self.x_pos = 0
        self.y_pos = 0
        
        # Widgets
        self.header_lbl: Optional[tk.Label] = None
        self.table_canvas: Optional[AutoScrollCanvas] = None
        self.lbl_board_title: Optional[tk.Label] = None
        self.board_canvas: Optional[AutoScrollCanvas] = None
        self.frame_events: Optional[ttk.Frame] = None
        self.ticker: Optional[ScrollingTicker] = None
        
        self._build_ui()
        self._setup_bindings()
        self._create_context_menu()
    
    def _build_ui(self):
        """Build presenter UI"""
        # Configure grid
        self.grid_columnconfigure(0, weight=1000)
        self.grid_columnconfigure(1, weight=350)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        
        # Header
        self.header_lbl = tk.Label(
            self,
            text="",
            font=("Helvetica", 24, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        self.header_lbl.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Tables canvas
        self.table_canvas = AutoScrollCanvas(self, bg="#ecf0f1")
        self.table_canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.table_canvas.start_autoscroll()
        
        # Leaderboard
        self.lbl_board_title = tk.Label(
            self,
            text="",
            font=("Helvetica", 16, "bold"),
            bg="#2c3e50",
            fg="#f1c40f"
        )
        self.lbl_board_title.grid(row=0, column=1, sticky="s")
        
        self.board_canvas = AutoScrollCanvas(self, bg="#34495e")
        self.board_canvas.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)
        self.board_canvas.start_autoscroll()
        
        # Events ticker
        self.frame_events = ttk.Frame(self, bg="#e74c3c", padx=0, pady=0)
        self.frame_events.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        
        self.ticker = ScrollingTicker(
            self.frame_events,
            bg="#e74c3c",
            fg="white",
            font=("Helvetica", 18, "bold"),
            height=40
        )
        self.ticker.pack(fill="both", expand=True)
        
        self.frame_events.grid_remove()
        
        # Initial text
        self._refresh_static_text()
    
    def _setup_bindings(self):
        """Setup mouse bindings for dragging"""
        self.bind("<ButtonPress-1>", self._start_move)
        self.bind("<B1-Motion>", self._do_move)
        self.bind("<Button-3>", self._show_context_menu)
    
    def _create_context_menu(self):
        """Create context menu"""
        self.context_menu = Menu(self, tearoff=0)
        self.context_menu.add_command(
            label="Toggle Frameless",
            command=self._toggle_frameless
        )
        self.context_menu.add_separator()
        self.context_menu.add_command(
            label="Close View",
            command=self.destroy
        )
    
    def _start_move(self, event):
        """Start window move"""
        self.x_pos = event.x
        self.y_pos = event.y
    
    def _do_move(self, event):
        """Handle window dragging"""
        if not self.is_frameless:
            return
        
        delta_x = event.x - self.x_pos
        delta_y = event.y - self.y_pos
        
        x = self.winfo_x() + delta_x
        y = self.winfo_y() + delta_y
        
        self.geometry(f"+{x}+{y}")
    
    def _show_context_menu(self, event):
        """Show context menu"""
        self.context_menu.post(event.x_root, event.y_root)
    
    def _toggle_frameless(self):
        """Toggle frameless mode"""
        was_zoomed = (self.state() == 'zoomed')
        current_geom = self.geometry()
        
        self.is_frameless = not self.is_frameless
        
        # Hide to prevent flickering
        self.withdraw()
        
        # If maximized, restore first
        if was_zoomed:
            self.state('normal')
            self.update_idletasks()
        
        # Apply override
        self.overrideredirect(self.is_frameless)
        
        # Restore geometry
        self.geometry(current_geom)
        
        # Show and bring to front
        self.deiconify()
        self.lift()
    
    def _refresh_static_text(self):
        """Refresh static texts"""
        self.lbl_board_title.config(
            text=self.translator.get("tab_leaderboard").upper()
        )
        
        if not self.last_tables and not self.is_finished:
            self.header_lbl.config(text=self.translator.get("header_waiting"))
    
    def update_language(self, lang_code: str):
        """Update language"""
        # Language is handled by parent via update_texts
    
    def update_layout_weights(self, ratio: float):
        """Update layout column weights"""
        self.grid_columnconfigure(1, weight=int(1000 * ratio))
    
    def update_speeds(self, table_speed: int, board_speed: int, ticker_speed: int):
        """Update scroll speeds"""
        self.table_canvas.set_speed(table_speed)
        self.board_canvas.set_speed(board_speed)
        self.ticker.set_speed(ticker_speed)
    
    def show_intermission(self, players: List[Player], eliminated: List[Player],
                         damaged: List[Player], life_label: str):
        """Show intermission/results screen"""
        self.header_lbl.config(
            text=self.translator.get("header_results"),
            fg="#f39c12"
        )
        
        # Clear tables canvas
        table_frame = self.table_canvas.frame
        for widget in table_frame.winfo_children():
            widget.destroy()
        
        # Eliminated frame
        elim_frame = tk.Frame(table_frame, bg="white", bd=2, relief="groove")
        elim_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(
            elim_frame,
            text=self.translator.get("title_elim"),
            bg="#e74c3c",
            fg="white",
            font=("Arial", 20, "bold")
        ).pack(fill='x')
        
        for player in eliminated:
            tk.Label(
                elim_frame,
                text=f"{player.avatar} {player.name}",
                bg="white",
                font=("Arial", 16, "bold"),
                fg="#e74c3c"
            ).pack(pady=2)
        
        # Damaged frame
        dmg_frame = tk.Frame(table_frame, bg="white", bd=2, relief="groove")
        dmg_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(
            dmg_frame,
            text=self.translator.get("title_dmg"),
            bg="#f39c12",
            fg="white",
            font=("Arial", 20, "bold")
        ).pack(fill='x')
        
        for player in damaged:
            tk.Label(
                dmg_frame,
                text=f"{player.avatar} {player.name} ({player.life})",
                bg="white",
                font=("Arial", 16),
                fg="#2c3e50"
            ).pack(pady=2)
        
        # Update leaderboard
        self._refresh_board(players)
        
        # Hide ticker
        self.frame_events.grid_remove()
        
        self.table_canvas.update_idletasks()
    
    def update_view(self, tables: List[List[Player]], players: List[Player],
                   round_num: int, events: List[str], cols_count: int,
                   selections: List[str], life_label: str, is_finished: bool):
        """Update main presenter view"""
        self.last_tables = tables
        self.last_players = players
        self.is_finished = is_finished
        self.cols_count = cols_count
        self.current_selections = selections
        self.life_label = life_label
        
        # Update header
        if is_finished:
            self.header_lbl.config(
                text=self.translator.get("header_finished"),
                fg="#f1c40f"
            )
        else:
            self.header_lbl.config(
                text=f"{self.translator.get('header_round')} {round_num}",
                fg="white"
            )
        
        # Refresh displays
        self._refresh_tables()
        self._refresh_board(players)
        
        # Update ticker
        if events:
            self.frame_events.grid()
            self.ticker.set_text("   ||   ".join(events))
        else:
            self.frame_events.grid_remove()
        
        self.table_canvas.update_idletasks()
    
    def _refresh_tables(self):
        """Refresh tables display"""
        table_frame = self.table_canvas.frame
        
        # Clear existing
        for widget in table_frame.winfo_children():
            widget.destroy()
        
        # Tournament finished
        if self.is_finished:
            if self.last_players:
                winner = self.last_players[0]
                tk.Label(
                    table_frame,
                    text=f"{self.translator.get('winner')}\n{winner.avatar}\n{winner.name}",
                    bg="#ecf0f1",
                    font=("Arial", 50, "bold"),
                    fg="#d35400"
                ).pack(expand=True, pady=50)
            return
        
        # No tables
        if not self.last_tables:
            return
        
        # Create tables grid
        cols = max(1, self.cols_count)
        table_frame.grid_columnconfigure(cols - 1, weight=1)
        
        for i, table in enumerate(self.last_tables):
            row = i // cols
            col = i % cols
            
            # Table frame
            frame = tk.Frame(table_frame, bg="white", bd=2, relief="groove")
            frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            # Table header
            tk.Label(
                frame,
                text=f"{self.translator.get('table')} {i + 1}",
                bg=CONST.COLOR_PRIMARY,
                fg="white",
                font=("Arial", 12, "bold")
            ).pack(fill="x")
            
            # Players
            for player in table:
                player_frame = tk.Frame(frame, bg="white")
                player_frame.pack(anchor="w", pady=2, padx=5)
                
                # Avatar
                tk.Label(
                    player_frame,
                    text=player.avatar,
                    font=("Segoe UI Emoji", 22),
                    bg="white"
                ).pack(side="left", padx=2)
                
                # Name and life
                tk.Label(
                    player_frame,
                    text=f"{player.name} ({player.life} {self.life_label})",
                    font=("Arial", 14),
                    bg="white"
                ).pack(side="left")
                
                # Selection indicator
                if player.name in self.current_selections:
                    indicator = tk.Canvas(
                        player_frame,
                        width=30,
                        height=30,
                        bg="white",
                        highlightthickness=0
                    )
                    indicator.pack(side='left', padx=5)
                    
                    # Create X mark
                    for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 1), (0, -1), (1, 0), (-1, 0)]:
                        indicator.create_text(
                            15 + dx,
                            15 + dy,
                            text="\\",
                            font=("Arial", 22, "bold"),
                            fill="black"
                        )
                    
                    indicator.create_text(
                        15,
                        15,
                        text="\\",
                        font=("Arial", 22, "bold"),
                        fill="red"
                    )
    
    def _refresh_board(self, players: List[Player]):
        """Refresh leaderboard display"""
        board_frame = self.board_canvas.frame
        
        # Clear existing
        for widget in board_frame.winfo_children():
            widget.destroy()
        
        # Add players
        for idx, player in enumerate(players, 1):
            # Determine colors
            if player.is_active:
                bg = "#34495e"
                fg = "#2ecc71"
                info = f"{player.life} {self.life_label}"
            else:
                bg = "#34495e"
                fg = "#95a5a6"
                info = f"{self.translator.get('rd')} {player.eliminated_round}"
            
            # Player row
            row = tk.Frame(board_frame, bg=bg)
            row.pack(fill='x', pady=2)
            
            # Rank
            tk.Label(
                row,
                text=f"{idx}.",
                bg=bg,
                fg=fg,
                font=("Arial", 16, "bold")
            ).pack(side='left', padx=5)
            
            # Avatar
            tk.Label(
                row,
                text=player.avatar,
                bg=bg,
                fg=fg,
                font=("Segoe UI Emoji", 18)
            ).pack(side='left', padx=5)
            
            # Name and info
            tk.Label(
                row,
                text=f"{player.name} : {info}",
                bg=bg,
                fg=fg,
                font=("Arial", 16, "bold")
            ).pack(side='left')
    
    def update_texts(self):
        """Update all texts for current language"""
        self._refresh_static_text()
        
        # Update board title
        self.lbl_board_title.config(
            text=self.translator.get("tab_leaderboard").upper()
        )
        
        # Re-render if we have data
        if self.last_tables is not None:
            if self.is_finished:
                # Show winner
                if self.last_players:
                    self._refresh_tables()
            else:
                # Update tables with new translations
                self._refresh_tables()
                self._refresh_board(self.last_players if self.last_players else [])
    
    def refresh(self):
        """Refresh the view"""
        # Re-render with current data
        if self.last_tables is not None and self.last_players is not None:
            self._refresh_tables()
            self._refresh_board(self.last_players)