"""
Standings/leaderboard tab view
"""
import tkinter as tk
from tkinter import ttk, simpledialog
from typing import List, Optional, Callable

from models.player import Player
from views.base_view import BaseView
from utils.constants import CONST


class StandingsView(BaseView):
    """Standings/leaderboard tab"""
    
    def __init__(self, parent, dispatcher, translator, widget_factory,
                 on_edit_life: Callable[[str, int], None]):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self.on_edit_life = on_edit_life
        self.players: List[Player] = []
        self.life_label = "Leben"
        
        # Widgets
        self.tree: Optional[ttk.Treeview] = None
        self.edit_btn: Optional[ttk.Button] = None
        
        self._build_ui()
    
    def _build_ui(self):
        """Build standings UI"""
        main_frame = self.widget_factory.create_card_frame(self.parent, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        # Treeview for standings
        self._build_treeview(main_frame)
        
        # Edit button
        self._build_edit_button()
    
    def _build_treeview(self, parent):
        """Build treeview for standings"""
        columns = ("Rank", "Name", "Life", "Status")
        
        self.tree = ttk.Treeview(parent, columns=columns, show='headings', style="Treeview")
        
        # Configure columns
        self.tree.heading("Rank", text="#")
        self.tree.column("Rank", width=50, anchor="center")
        
        self.tree.heading("Name", text=self.translator.get("name"))
        self.tree.column("Name", width=300)
        
        self.tree.heading("Life", text=self.life_label)
        self.tree.column("Life", width=100, anchor="center")
        
        self.tree.heading("Status", text="Status")
        self.tree.column("Status", width=150, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def _build_edit_button(self):
        """Build edit life button"""
        btn_frame = ttk.Frame(self.parent, style="Card.TFrame", padding=10)
        btn_frame.pack(fill='x')
        
        self.edit_btn = ttk.Button(
            btn_frame,
            text=self.translator.get("btn_edit_life"),
            command=self._edit_selected_life
        )
        self.edit_btn.pack(side='right')
    
    def _edit_selected_life(self):
        """Edit life of selected player"""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        
        if len(values) >= 2:
            # Find player by name (avatar + name in values[1])
            target_value = values[1]
            
            # Extract name (remove avatar)
            for player in self.players:
                display_name = f"{player.avatar} {player.name}"
                if display_name == target_value:
                    new_life = simpledialog.askinteger(
                        self.translator.get("btn_edit_life"),
                        f"New value for {player.name}:",
                        initialvalue=player.life
                    )
                    
                    if new_life is not None:
                        self.on_edit_life(player.name, new_life)
                    break
    
    def update_standings(self, players: List[Player], life_label: str):
        """Update standings display"""
        self.players = players
        self.life_label = life_label
        
        # Update tree heading
        self.tree.heading("Life", text=life_label)
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add players
        for i, player in enumerate(players, 1):
            status = self.translator.get("alive") if player.is_active else self.translator.get("dead")
            
            self.tree.insert(
                "",
                "end",
                values=(
                    i,
                    f"{player.avatar} {player.name}",
                    player.life,
                    status
                ),
                tags=("active" if player.is_active else "out",)
            )
        
        # Configure tags
        self.tree.tag_configure("out", background="#fff0f0", foreground="#95a5a6")
        self.tree.tag_configure("active", background="white", foreground=CONST.COLOR_TEXT)
    
    def update_texts(self):
        """Update all texts for current language"""
        # Update tree headings
        self.tree.heading("Name", text=self.translator.get("name"))
        
        # Update edit button
        self.edit_btn.config(text=self.translator.get("btn_edit_life"))
        
        # Update player statuses
        for item in self.tree.get_children():
            values = self.tree.item(item)['values']
            if len(values) >= 4:
                player_name = values[1]
                
                # Find player
                for player in self.players:
                    display_name = f"{player.avatar} {player.name}"
                    if display_name == player_name:
                        status = self.translator.get("alive") if player.is_active else self.translator.get("dead")
                        self.tree.item(item, values=(values[0], values[1], values[2], status))
                        break
    
    def refresh(self):
        """Refresh the view"""
        # Re-display standings with current players
        if self.players:
            self.update_standings(self.players, self.life_label)