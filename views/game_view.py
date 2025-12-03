"""
Game control tab view
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List, Optional, Callable

from models.player import Player
from views.base_view import BaseView
from utils.constants import CONST, EventType
from views.widgets import AutoScrollCanvas, ResponsiveGrid


class GameView(BaseView):
    """Game control tab for managing rounds"""
    
    def __init__(self, parent, dispatcher, translator, widget_factory,
                 on_process_round: Callable[[Dict[int, str]], None],
                 on_start_next_round: Callable[[], None],
                 on_add_late_player: Callable[[], None],
                 on_reroll_tables: Callable[[], None]):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self.on_process_round = on_process_round
        self.on_start_next_round = on_start_next_round
        self.on_add_late_player = on_add_late_player
        self.on_reroll_tables = on_reroll_tables
        
        # State
        self.current_tables: List[List[Player]] = []
        self.selections: Dict[int, tk.StringVar] = {}
        self.is_intermission_state = False
        self.round_number = 0
        
        # Widgets
        self.round_lbl: Optional[ttk.Label] = None
        self.canvas: Optional[AutoScrollCanvas] = None
        self.scrollable_frame: Optional[ttk.Frame] = None
        self.submit_btn: Optional[tk.Button] = None
        self.btn_show_next: Optional[tk.Button] = None
        
        # Layout helper
        self.responsive_grid: Optional[ResponsiveGrid] = None
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the game UI"""
        # Main frame
        main_frame = self.widget_factory.create_card_frame(self.parent, padding=15)
        main_frame.pack(fill='both', expand=True)
        
        # Header section
        self._build_header_section(main_frame)
        
        # Game canvas area
        self._build_game_canvas(main_frame)
        
        # Action buttons
        self._build_action_buttons()
    
    def _build_header_section(self, parent):
        """Build header section with round info and controls"""
        header = ttk.Frame(parent, style="Card.TFrame")
        header.pack(fill='x', padx=10, pady=10)
        
        # Round label
        self.round_lbl = self.widget_factory.create_header_label(
            header,
            text=self.translator.get("lbl_not_started"),
            foreground=CONST.COLOR_PRIMARY
        )
        self.round_lbl.pack(side='left')
        
        # Table size control
        table_frame = ttk.Frame(header, style="Card.TFrame")
        table_frame.pack(side='left', padx=30)
        
        self.widget_factory.create_card_label(
            table_frame,
            text=self.translator.get("max_per_table")
        ).pack(side='left')
        
        # Table size will be connected by main app
        self.table_size_var = tk.IntVar(value=CONST.DEFAULT_MAX_TABLE_SIZE)
        
        # Action buttons in header
        btn_frame = ttk.Frame(header, style="Card.TFrame")
        btn_frame.pack(side='right')
        
        self.widget_factory.create_primary_button(
            btn_frame,
            text=self.translator.get("btn_add_late"),
            command=self._add_late_player
        ).pack(side='right', padx=5)
        
        self.widget_factory.create_primary_button(
            btn_frame,
            text=self.translator.get("btn_reroll"),
            command=self._reroll_tables
        ).pack(side='right', padx=5)
    
    def _build_game_canvas(self, parent):
        """Build scrollable game canvas"""
        # Canvas with scrollbar
        self.canvas = AutoScrollCanvas(parent, bg=CONST.COLOR_BG)
        self.scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.canvas.yview)
        
        self.scrollable_frame = ttk.Frame(self.canvas, style="TFrame")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width)
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Layout
        self.canvas.pack(side="left", fill="both", expand=True, padx=0, pady=10)
        self.scrollbar.pack(side="right", fill="y", pady=10)
        
        # Mousewheel binding
        self._bind_mousewheel(self.canvas, self.canvas)
        self._bind_mousewheel(self.scrollable_frame, self.canvas)
        
        # Responsive grid
        self.responsive_grid = ResponsiveGrid(self.scrollable_frame)
    
    def _build_action_buttons(self):
        """Build action buttons at bottom"""
        btn_frame = ttk.Frame(self.parent, padding=20, style="Card.TFrame")
        btn_frame.pack(fill='x', side='bottom')
        
        # Confirm results button
        self.submit_btn = tk.Button(
            btn_frame,
            text=self.translator.get("btn_confirm"),
            bg=CONST.COLOR_DANGER,
            fg="white",
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            command=self._process_round,
            state='disabled'
        )
        self.submit_btn.pack(fill='x', expand=True, padx=5, pady=5)
        
        # Next round button
        self.btn_show_next = tk.Button(
            btn_frame,
            text=self.translator.get("btn_show_next"),
            bg="#bdc3c7",
            fg="white",
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            command=self._start_next_round,
            state='disabled'
        )
        self.btn_show_next.pack(fill='x', expand=True, padx=5, pady=5)
    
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
    
    def _add_late_player(self):
        """Add late player"""
        self.on_add_late_player()
    
    def _reroll_tables(self):
        """Reroll tables"""
        if self.current_tables and messagebox.askyesno(
            "Reroll",
            self.translator.get("btn_reroll") + "?"
        ):
            self.on_reroll_tables()
    
    def _process_round(self):
        """Process round results"""
        if not self.current_tables:
            return
        
        # Get selections
        selections = {}
        for i, var in self.selections.items():
            selection = var.get()
            if selection and selection != "SKIP":
                selections[i] = selection
        
        if not selections:
            messagebox.showwarning(
                self.translator.get("msg_error"),
                self.translator.get("msg_missing")
            )
            return
        
        if not messagebox.askyesno(
            self.translator.get("msg_confirm"),
            self.translator.get("msg_confirm")
        ):
            return
        
        self.on_process_round(selections)
    
    def _start_next_round(self):
        """Start next round"""
        if not messagebox.askyesno(
            self.translator.get("msg_confirm"),
            self.translator.get("msg_start_next")
        ):
            return
        
        self.on_start_next_round()
    
    def _on_selection_change(self, *args):
        """Handle selection change"""
        if self.is_intermission_state:
            return
        
        # Check if all tables have a selection
        all_selected = all(var.get() != "" for var in self.selections.values())
        
        if all_selected:
            self.submit_btn.config(state='normal', bg=CONST.COLOR_DANGER)
        else:
            self.submit_btn.config(state='disabled', bg="#bdc3c7")
    
    def update_tables(self, tables: List[List[Player]], life_label: str):
        """Update displayed tables"""
        self.current_tables = tables
        self.selections = {}
        
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Determine input state
        input_state = 'disabled' if self.is_intermission_state else 'normal'
        
        # Create tables
        for i, table in enumerate(tables):
            # Create table frame
            table_frame = self.widget_factory.create_card_labelframe(
                self.scrollable_frame,
                text=f"{self.translator.get('table')} {i + 1}",
                padding=15
            )
            
            # Add to responsive grid
            self.responsive_grid.add_widget(table_frame, i, 0)
            
            # Selection variable
            self.selections[i] = tk.StringVar(value="")
            self.selections[i].trace_add("write", self._on_selection_change)
            
            # Skip option
            skip_frame = ttk.Frame(table_frame, bg=CONST.COLOR_CARD)
            skip_frame.pack(anchor='w', pady=2)
            
            ttk.Radiobutton(
                skip_frame,
                text=self.translator.get("skip_opt"),
                variable=self.selections[i],
                value="SKIP",
                state=input_state,
                style="Card.TRadiobutton"
            ).pack(side='left')
            
            # Player options
            for player in table:
                player_frame = ttk.Frame(table_frame, bg=CONST.COLOR_CARD)
                player_frame.pack(anchor='w', pady=6)
                
                # Radio button
                ttk.Radiobutton(
                    player_frame,
                    variable=self.selections[i],
                    value=player.name,
                    state=input_state,
                    style="Card.TRadiobutton"
                ).pack(side='left')
                
                # Avatar
                tk.Label(
                    player_frame,
                    text=player.avatar,
                    font=("Segoe UI Emoji", 20),
                    bg=CONST.COLOR_CARD
                ).pack(side='left', padx=5)
                
                # Name and life
                tk.Label(
                    player_frame,
                    text=f"{player.name} ({player.life} {life_label})",
                    font=("Segoe UI", 11, "bold"),
                    bg=CONST.COLOR_CARD,
                    fg=CONST.COLOR_TEXT
                ).pack(side='left')
        
        # Arrange in grid
        self.responsive_grid._rearrange_grid()
    
    def set_intermission_state(self, is_intermission: bool):
        """Set intermission state"""
        self.is_intermission_state = is_intermission
        
        if is_intermission:
            self.submit_btn.config(state='disabled', bg="#bdc3c7")
            self.btn_show_next.config(state='normal', bg=CONST.COLOR_SUCCESS)
        else:
            self.submit_btn.config(state='disabled', bg="#bdc3c7")
            self.btn_show_next.config(state='disabled', bg="#bdc3c7")
    
    def update_round_info(self, round_number: int, active_players: int):
        """Update round information"""
        self.round_number = round_number
        
        if round_number == 0:
            self.round_lbl.config(text=self.translator.get("lbl_not_started"))
        else:
            self.round_lbl.config(
                text=f"{self.translator.get('header_round')} {round_number} ({active_players} players)"
            )
    
    def update_texts(self):
        """Update all texts for current language"""
        # Update round label
        if self.round_number == 0:
            self.round_lbl.config(text=self.translator.get("lbl_not_started"))
        else:
            active_players = sum(1 for table in self.current_tables for _ in table)
            self.round_lbl.config(
                text=f"{self.translator.get('header_round')} {self.round_number} ({active_players} players)"
            )
        
        # Update buttons
        self.submit_btn.config(text=self.translator.get("btn_confirm"))
        self.btn_show_next.config(text=self.translator.get("btn_show_next"))
        
        # Update table labels
        for i, table in enumerate(self.current_tables):
            # This would need reference to table frames
            pass
    
    def refresh(self):
        """Refresh the view"""
        # Re-render tables
        if self.current_tables:
            # Need life label from somewhere
            self.update_tables(self.current_tables, "Leben")  # Default
    
    def clear_tables(self):
        """Clear tables display"""
        self.current_tables = []
        self.selections = {}
        
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()