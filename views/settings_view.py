"""
Settings tab view
"""
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable

from views.base_view import BaseView
from utils.constants import CONST


class SettingsView(BaseView):
    """Settings tab for configuration"""
    
    def __init__(self, parent, dispatcher, translator, widget_factory,
                 on_layout_change: Callable[[], None],
                 on_speed_change: Callable[[], None],
                 on_language_change: Callable[[str], None]):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self.on_layout_change = on_layout_change
        self.on_speed_change = on_speed_change
        self.on_language_change = on_language_change
        
        # Variables
        self.game_cols_var: Optional[tk.IntVar] = None
        self.pres_cols_var: Optional[tk.IntVar] = None
        self.pres_board_width_var: Optional[tk.DoubleVar] = None
        self.life_label_var: Optional[tk.StringVar] = None
        self.speed_table_var: Optional[tk.IntVar] = None
        self.speed_board_var: Optional[tk.IntVar] = None
        self.speed_ticker_var: Optional[tk.IntVar] = None
        self.lang_var: Optional[tk.StringVar] = None
        
        self._build_ui()
    
    def _build_ui(self):
        """Build settings UI"""
        main_frame = self.widget_factory.create_card_frame(self.parent, padding=30)
        main_frame.pack(fill='both', expand=True)
        
        # Layout settings
        self._build_layout_settings(main_frame)
        
        # Scroll speeds
        self._build_scroll_speeds(main_frame)
    
    def _build_layout_settings(self, parent):
        """Build layout settings section"""
        layout_frame = self.widget_factory.create_card_labelframe(
            parent,
            text=self.translator.get("layout_settings"),
            padding=20
        )
        layout_frame.pack(fill='x', pady=10)
        
        # Language
        lang_row = ttk.Frame(layout_frame, style="Card.TFrame")
        lang_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            lang_row,
            text=self.translator.get("language")
        ).pack(side='left')
        
        self.lang_var = tk.StringVar(value="Deutsch")
        lang_combo = ttk.Combobox(
            lang_row,
            textvariable=self.lang_var,
            values=["Deutsch", "English"],
            state="readonly"
        )
        lang_combo.pack(side='right')
        lang_combo.bind("<<ComboboxSelected>>", self._on_language_selected)
        
        # Life label
        life_row = ttk.Frame(layout_frame, style="Card.TFrame")
        life_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            life_row,
            text=self.translator.get("custom_life_name")
        ).pack(side='left')
        
        self.life_label_var = tk.StringVar(value="Leben")
        life_entry = ttk.Entry(life_row, textvariable=self.life_label_var)
        life_entry.pack(side='right')
        life_entry.bind("<Return>", lambda e: self.on_layout_change())
        
        # Game grid columns
        game_cols_row = ttk.Frame(layout_frame, style="Card.TFrame")
        game_cols_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            game_cols_row,
            text=self.translator.get("game_grid")
        ).pack(side='left')
        
        self.game_cols_var = tk.IntVar(value=CONST.DEFAULT_GAME_COLS)
        game_cols_spin = ttk.Spinbox(
            game_cols_row,
            from_=1,
            to=10,
            width=3,
            textvariable=self.game_cols_var
        )
        game_cols_spin.pack(side='right')
        game_cols_spin.bind("<Return>", lambda e: self.on_layout_change())
        
        # Presenter grid columns
        pres_cols_row = ttk.Frame(layout_frame, style="Card.TFrame")
        pres_cols_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            pres_cols_row,
            text=self.translator.get("pres_grid")
        ).pack(side='left')
        
        self.pres_cols_var = tk.IntVar(value=CONST.DEFAULT_PRES_COLS)
        pres_cols_spin = ttk.Spinbox(
            pres_cols_row,
            from_=1,
            to=10,
            width=3,
            textvariable=self.pres_cols_var
        )
        pres_cols_spin.pack(side='right')
        pres_cols_spin.bind("<Return>", lambda e: self.on_layout_change())
        
        # Presenter ratio
        pres_ratio_row = ttk.Frame(layout_frame, style="Card.TFrame")
        pres_ratio_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            pres_ratio_row,
            text=self.translator.get("pres_ratio")
        ).pack(side='left')
        
        self.pres_board_width_var = tk.DoubleVar(value=CONST.DEFAULT_PRES_RATIO)
        pres_ratio_spin = ttk.Spinbox(
            pres_ratio_row,
            from_=0.1,
            to=1.5,
            increment=0.01,
            format="%.2f",
            width=5,
            textvariable=self.pres_board_width_var
        )
        pres_ratio_spin.pack(side='right')
        pres_ratio_spin.bind("<Return>", lambda e: self.on_layout_change())
    
    def _build_scroll_speeds(self, parent):
        """Build scroll speed settings"""
        speed_frame = self.widget_factory.create_card_labelframe(
            parent,
            text=self.translator.get("scroll_speeds"),
            padding=20
        )
        speed_frame.pack(fill='x', pady=10)
        
        # Table scroll speed
        table_speed_row = ttk.Frame(speed_frame, style="Card.TFrame")
        table_speed_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            table_speed_row,
            text=self.translator.get("speed_table")
        ).pack(side='left')
        
        self.speed_table_var = tk.IntVar(value=CONST.DEFAULT_SCROLL_SPEEDS[0])
        table_speed_scale = ttk.Scale(
            table_speed_row,
            from_=1,
            to=10,
            variable=self.speed_table_var,
            command=lambda v: self.on_speed_change()
        )
        table_speed_scale.pack(side='right', fill='x', expand=True, padx=5)
        
        # Board scroll speed
        board_speed_row = ttk.Frame(speed_frame, style="Card.TFrame")
        board_speed_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            board_speed_row,
            text=self.translator.get("speed_board")
        ).pack(side='left')
        
        self.speed_board_var = tk.IntVar(value=CONST.DEFAULT_SCROLL_SPEEDS[1])
        board_speed_scale = ttk.Scale(
            board_speed_row,
            from_=1,
            to=10,
            variable=self.speed_board_var,
            command=lambda v: self.on_speed_change()
        )
        board_speed_scale.pack(side='right', fill='x', expand=True, padx=5)
        
        # Ticker scroll speed
        ticker_speed_row = ttk.Frame(speed_frame, style="Card.TFrame")
        ticker_speed_row.pack(fill='x', pady=5)
        
        self.widget_factory.create_card_label(
            ticker_speed_row,
            text=self.translator.get("speed_ticker")
        ).pack(side='left')
        
        self.speed_ticker_var = tk.IntVar(value=CONST.DEFAULT_SCROLL_SPEEDS[2])
        ticker_speed_scale = ttk.Scale(
            ticker_speed_row,
            from_=1,
            to=10,
            variable=self.speed_ticker_var,
            command=lambda v: self.on_speed_change()
        )
        ticker_speed_scale.pack(side='right', fill='x', expand=True, padx=5)
    
    def _on_language_selected(self, event):
        """Handle language selection"""
        lang_map = {"Deutsch": "de", "English": "en"}
        selected = self.lang_var.get()
        if selected in lang_map:
            self.on_language_change(lang_map[selected])
    
    def update_texts(self):
        """Update all texts for current language"""
        # This view updates dynamically via translator
        # The actual texts are bound to translator calls
        pass
    
    def refresh(self):
        """Refresh the view"""
        pass