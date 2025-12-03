"""
Setup tab view for player registration and tournament configuration
"""
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable

from models.player import Player
from models.exceptions import PlayerExistsError, InsufficientPlayersError
from views.base_view import BaseView
from utils.constants import CONST, EventType
from views.widgets import AutoScrollCanvas, ToolTip


class SetupView(BaseView):
    """Setup tab for player registration and tournament configuration"""
    
    def __init__(self, parent, dispatcher, translator, widget_factory,
                 on_add_player: Callable[[str, str], Optional[Player]],
                 on_remove_player: Callable[[Player], None],
                 on_start_tournament: Callable[[], None],
                 on_config_change: Callable[[], None]):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self.on_add_player = on_add_player
        self.on_remove_player = on_remove_player
        self.on_start_tournament = on_start_tournament
        self.on_config_change = on_config_change
        
        self.players = []
        
        # Widgets
        self.btn_start_game: Optional[ttk.Button] = None
        self.lbl_config_val: Optional[ttk.Label] = None
        self.avatar_var: tk.StringVar = None
        self.name_entry: Optional[ttk.Entry] = None
        self.lbl_preview: Optional[tk.Label] = None
        self.setup_canvas: Optional[AutoScrollCanvas] = None
        self.setup_scroll_frame: Optional[ttk.Frame] = None
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the setup UI"""
        # Main frame
        main_frame = self.widget_factory.create_card_frame(self.parent)
        main_frame.pack(fill='both', expand=True)
        
        # Start button at bottom
        self.btn_start_game = self.widget_factory.create_success_button(
            main_frame,
            text=self.translator.get("btn_start"),
            command=self._start_tournament
        )
        self.btn_start_game.pack(side='bottom', fill='x', ipady=10, pady=20)
        
        # Configuration section
        self._build_config_section(main_frame)
        
        # Input section
        self._build_input_section(main_frame)
        
        # Player list section
        self._build_player_list_section(main_frame)
    
    def _build_config_section(self, parent):
        """Build configuration section"""
        config_frame = self.widget_factory.create_card_labelframe(
            parent,
            text=self.translator.get("config"),
            padding=20
        )
        config_frame.pack(fill='x', pady=5)
        
        # Game mode selection
        mode_frame = ttk.Frame(config_frame, style="Card.TFrame")
        mode_frame.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(mode_frame, text=self.translator.get("mode")).pack(side='left')
        
        # Mode will be handled by main app
        self.mode_var = tk.StringVar(value=CONST.DEFAULT_GAME_MODE)
        
        # Start value
        value_frame = ttk.Frame(config_frame, style="Card.TFrame")
        value_frame.pack(fill='x', pady=10)
        
        self.lbl_config_val = self.widget_factory.create_card_label(
            value_frame, 
            text=self.translator.get("start_val_desc")
        )
        self.lbl_config_val.pack(side='left')
        
        # Table settings
        table_frame = ttk.Frame(config_frame, style="Card.TFrame")
        table_frame.pack(fill='x', pady=10)
        
        self.widget_factory.create_card_label(table_frame, text=self.translator.get("max_per_table")).pack(side='left')
        
        # These will be connected by main app
        self.table_size_var = tk.IntVar(value=CONST.DEFAULT_MAX_TABLE_SIZE)
        self.max_tables_var = tk.IntVar(value=CONST.DEFAULT_MAX_TABLES)
        self.config_val_var = tk.IntVar(value=CONST.DEFAULT_START_LIVES)
    
    def _build_input_section(self, parent):
        """Build player input section"""
        input_frame = self.widget_factory.create_card_frame(parent)
        input_frame.pack(fill='x', pady=25)
        
        # Controls
        ctrl_frame = ttk.Frame(input_frame, style="Card.TFrame")
        ctrl_frame.pack(side='left', fill='y', padx=(0, 20))
        
        # Avatar selection
        self.widget_factory.create_card_label(ctrl_frame, text=self.translator.get("avatar")).pack(anchor='w')
        
        self.avatar_var = tk.StringVar(value=CONST.AVATARS[0])
        self.avatar_combo = self.widget_factory.create_emoji_combobox(
            ctrl_frame,
            values=CONST.AVATARS,
            textvariable=self.avatar_var
        )
        self.avatar_combo.pack(anchor='w', pady=5)
        self.avatar_combo.bind("<<ComboboxSelected>>", self._update_avatar_preview)
        
        # Name entry
        self.widget_factory.create_card_label(ctrl_frame, text=self.translator.get("name")).pack(anchor='w', pady=(15, 0))
        
        self.name_entry = ttk.Entry(ctrl_frame, font=("Segoe UI", 12))
        self.name_entry.pack(anchor='w', fill='x', pady=5)
        self.name_entry.bind("<Return>", lambda e: self._add_player())
        
        # Add button
        self.widget_factory.create_primary_button(
            ctrl_frame,
            text=self.translator.get("btn_add"),
            command=self._add_player
        ).pack(fill='x', pady=20)
        
        # Preview
        preview_frame = ttk.Frame(input_frame, borderwidth=1, relief="solid", style="Card.TFrame")
        preview_frame.pack(side='left', padx=30)
        
        self.lbl_preview = tk.Label(
            preview_frame,
            text=self.avatar_var.get(),
            font=("Segoe UI Emoji", 70),
            bg=CONST.COLOR_CARD
        )
        self.lbl_preview.pack(padx=20, pady=20)
    
    def _build_player_list_section(self, parent):
        """Build player list section"""
        self.list_container = self.widget_factory.create_card_labelframe(
            parent,
            text=self.translator.get("reg_players"),
            padding=10
        )
        self.list_container.pack(fill='both', expand=True, pady=10)
        
        # Scrollable canvas for player list
        self.setup_canvas = AutoScrollCanvas(self.list_container)
        self.setup_scrollbar = ttk.Scrollbar(
            self.list_container,
            orient="vertical",
            command=self.setup_canvas.yview
        )
        
        self.setup_scroll_frame = ttk.Frame(self.setup_canvas, style="Card.TFrame")
        self.setup_canvas.create_window((0, 0), window=self.setup_scroll_frame, anchor="nw")
        
        self.setup_scroll_frame.bind(
            "<Configure>",
            lambda e: self.setup_canvas.configure(scrollregion=self.setup_canvas.bbox("all"))
        )
        
        self.setup_canvas.configure(yscrollcommand=self.setup_scrollbar.set)
        
        self.setup_canvas.pack(side="left", fill="both", expand=True)
        self.setup_scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel
        self._bind_mousewheel(self.setup_canvas, self.setup_canvas)
        self._bind_mousewheel(self.setup_scroll_frame, self.setup_canvas)
    
    def _bind_mousewheel(self, widget, canvas):
        """Bind mousewheel to canvas"""
        widget.bind("<Enter>", lambda e: self._bound_to_mousewheel(canvas))
        widget.bind("<Leave>", lambda e: self._unbound_from_mousewheel(canvas))
    
    def _bound_to_mousewheel(self, canvas):
        """Bind mousewheel events to canvas"""
        canvas.bind_all("<MouseWheel>", lambda e: self._on_mousewheel(e, canvas))
        canvas.bind_all("<Button-4>", lambda e: self._on_mousewheel(e, canvas))
        canvas.bind_all("<Button-5>", lambda e: self._on_mousewheel(e, canvas))
    
    def _unbound_from_mousewheel(self, canvas):
        """Unbind mousewheel events from canvas"""
        canvas.unbind_all("<MouseWheel>")
        canvas.unbind_all("<Button-4>")
        canvas.unbind_all("<Button-5>")
    
    def _on_mousewheel(self, event, canvas):
        """Handle mousewheel scrolling"""
        if event.num == 5 or event.delta < 0:
            canvas.yview_scroll(1, "units")
        else:
            canvas.yview_scroll(-1, "units")
    
    def _update_avatar_preview(self, event=None):
        """Update avatar preview"""
        if self.lbl_preview:
            self.lbl_preview.config(text=self.avatar_var.get())
    
    def _add_player(self):
        """Add a new player"""
        name = self.name_entry.get().strip()
        if not name:
            return
        
        try:
            player = self.on_add_player(name, self.avatar_var.get())
            if player:
                self.players.append(player)
                self.name_entry.delete(0, tk.END)
                
                # Cycle to next avatar
                current_idx = CONST.AVATARS.index(self.avatar_var.get())
                next_idx = (current_idx + 1) % len(CONST.AVATARS)
                self.avatar_combo.current(next_idx)
                self._update_avatar_preview()
                
                self._refresh_player_list()
                
        except PlayerExistsError as e:
            messagebox.showwarning(
                self.translator.get("msg_error"),
                self.translator.get("msg_exists")
            )
    
    def _remove_player(self, player: Player):
        """Remove a player"""
        if messagebox.askyesno(
            self.translator.get("msg_remove_title"),
            f"{self.translator.get('msg_remove_body')} {player.name}?"
        ):
            self.on_remove_player(player)
            self.players.remove(player)
            self._refresh_player_list()
    
    def _start_tournament(self):
        """Start the tournament"""
        try:
            self.on_start_tournament()
        except InsufficientPlayersError:
            messagebox.showerror(
                self.translator.get("msg_error"),
                self.translator.get("msg_need_players")
            )
    
    def _refresh_player_list(self):
        """Refresh the player list display"""
        # Update container label
        count = len(self.players)
        self.list_container.config(
            text=f"{self.translator.get('reg_players')} [{count}]"
        )
        
        # Clear existing widgets
        for widget in self.setup_scroll_frame.winfo_children():
            widget.destroy()
        
        # Add player rows
        for player in self.players:
            row = self.widget_factory.create_player_row(
                self.setup_scroll_frame,
                player,
                on_delete=self._remove_player
            )
            
            # Bind mousewheel
            self._bind_mousewheel(row, self.setup_canvas)
            
            # Add life display
            life_label = self.widget_factory.create_card_label(
                row,
                text=f"({player.life} {self.translator.get('life', life_label='Leben')})"
            )
            life_label.pack(side='right', padx=10)
    
    def update_texts(self):
        """Update all texts for current language"""
        if self.btn_start_game:
            self.btn_start_game.config(text=self.translator.get("btn_start"))
        
        if self.list_container:
            count = len(self.players)
            self.list_container.config(
                text=f"{self.translator.get('reg_players')} [{count}]"
            )
        
        # Update other texts as needed
    
    def refresh(self):
        """Refresh the view"""
        self._refresh_player_list()
    
    def set_game_mode(self, mode: str):
        """Set game mode and update config label"""
        if mode == 'desc':
            self.lbl_config_val.config(text=self.translator.get("start_val_desc"))
        else:
            self.lbl_config_val.config(text=self.translator.get("start_val_asc"))
    
    def update_start_button(self, is_running: bool):
        """Update start button text and style"""
        if is_running:
            text = self.translator.get("btn_restart")
            style = "Danger.TButton"
        else:
            text = self.translator.get("btn_start")
            style = "Success.TButton"
        
        self.btn_start_game.config(text=text, style=style)