"""
Custom widgets and widget factory for the Tournament Manager
"""
import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, Any, Tuple, List
from utils.constants import CONST
from utils.event_dispatcher import EventDispatcher, EventType


class WidgetFactory:
    """Factory for creating consistent UI widgets"""
    
    def __init__(self, style: ttk.Style):
        self.style = style
        self._configure_styles()
    
    def _configure_styles(self):
        """Configure ttk styles"""
        try:
            self.style.theme_use('clam')
        except:
            pass
        
        # Global styles
        self.style.configure(".", 
                           background=CONST.COLOR_BG, 
                           font=CONST.FONT_MAIN, 
                           foreground=CONST.COLOR_TEXT)
        
        # Notebook (Tabs)
        self.style.configure("TNotebook", background=CONST.COLOR_BG, borderwidth=0)
        self.style.configure("TNotebook.Tab", 
                           background="#dfe6e9", 
                           padding=[15, 8], 
                           font=CONST.FONT_BOLD, 
                           foreground=CONST.COLOR_TEXT)
        self.style.map("TNotebook.Tab", 
                      background=[("selected", CONST.COLOR_CARD)], 
                      foreground=[("selected", CONST.COLOR_PRIMARY)])
        
        # Cards (White Areas)
        self.style.configure("Card.TFrame", background=CONST.COLOR_CARD, relief="flat")
        self.style.configure("Card.TLabelframe", 
                           background=CONST.COLOR_CARD, 
                           relief="solid", 
                           borderwidth=1, 
                           bordercolor="#dcdde1")
        self.style.configure("Card.TLabelframe.Label", 
                           background=CONST.COLOR_CARD, 
                           font=CONST.FONT_BOLD, 
                           foreground=CONST.COLOR_PRIMARY)
        
        # Labels
        self.style.configure("TLabel", 
                           background=CONST.COLOR_BG, 
                           font=CONST.FONT_MAIN, 
                           foreground=CONST.COLOR_TEXT)
        self.style.configure("Card.TLabel", 
                           background=CONST.COLOR_CARD, 
                           font=CONST.FONT_MAIN, 
                           foreground=CONST.COLOR_TEXT)
        self.style.configure("Header.TLabel", 
                           background=CONST.COLOR_BG, 
                           font=CONST.FONT_HEADER, 
                           foreground=CONST.COLOR_TEXT)
        self.style.configure("CardHeader.TLabel", 
                           background=CONST.COLOR_CARD, 
                           font=CONST.FONT_HEADER, 
                           foreground=CONST.COLOR_TEXT)
        
        # Buttons
        self.style.configure("TButton", 
                           font=CONST.FONT_BOLD, 
                           padding=8, 
                           relief="flat", 
                           background="#bdc3c7")
        self.style.map("TButton", background=[("active", "#95a5a6")])
        
        # Action Button Styles
        self.style.configure("Primary.TButton", 
                           background=CONST.COLOR_PRIMARY, 
                           foreground="white")
        self.style.map("Primary.TButton", background=[("active", "#2980b9")])
        
        self.style.configure("Success.TButton", 
                           background=CONST.COLOR_SUCCESS, 
                           foreground="white")
        self.style.map("Success.TButton", background=[("active", "#27ae60")])
        
        self.style.configure("Danger.TButton", 
                           background=CONST.COLOR_DANGER, 
                           foreground="white")
        self.style.map("Danger.TButton", background=[("active", "#c0392b")])
        
        # Radiobuttons
        self.style.configure("Card.TRadiobutton", 
                           background=CONST.COLOR_CARD, 
                           font=CONST.FONT_MAIN, 
                           foreground=CONST.COLOR_TEXT)
        self.style.map("Card.TRadiobutton", background=[("active", CONST.COLOR_CARD)])
        
        # Treeview
        self.style.configure("Treeview", 
                           rowheight=30, 
                           font=CONST.FONT_MAIN, 
                           background=CONST.COLOR_CARD, 
                           fieldbackground=CONST.COLOR_CARD, 
                           borderwidth=0)
        self.style.configure("Treeview.Heading", 
                           font=CONST.FONT_BOLD, 
                           padding=10, 
                           background="#ecf0f1")
        
        # Inputs
        self.style.configure("TEntry", padding=5, relief="flat", fieldbackground="white")
        self.style.configure("TSpinbox", padding=5)
        
        # Emoji Combobox
        self.style.configure("Emoji.TCombobox", font=CONST.FONT_EMOJI)
    
    def create_card_frame(self, parent, padding: int = 20, **kwargs) -> ttk.Frame:
        """Create a card-style frame"""
        return ttk.Frame(parent, style="Card.TFrame", padding=padding, **kwargs)
    
    def create_card_labelframe(self, parent, text: str = "", padding: int = 20, **kwargs) -> ttk.LabelFrame:
        """Create a card-style labeled frame"""
        return ttk.LabelFrame(parent, text=text, style="Card.TLabelframe", padding=padding, **kwargs)
    
    def create_header_label(self, parent, text: str = "", **kwargs) -> ttk.Label:
        """Create a header label"""
        return ttk.Label(parent, text=text, style="Header.TLabel", **kwargs)
    
    def create_card_label(self, parent, text: str = "", **kwargs) -> ttk.Label:
        """Create a label for card background"""
        return ttk.Label(parent, text=text, style="Card.TLabel", **kwargs)
    
    def create_primary_button(self, parent, text: str, command: Callable = None, **kwargs) -> ttk.Button:
        """Create a primary action button"""
        return ttk.Button(parent, text=text, command=command, style="Primary.TButton", **kwargs)
    
    def create_success_button(self, parent, text: str, command: Callable = None, **kwargs) -> ttk.Button:
        """Create a success action button"""
        return ttk.Button(parent, text=text, command=command, style="Success.TButton", **kwargs)
    
    def create_danger_button(self, parent, text: str, command: Callable = None, **kwargs) -> ttk.Button:
        """Create a danger action button"""
        return ttk.Button(parent, text=text, command=command, style="Danger.TButton", **kwargs)
    
    def create_emoji_combobox(self, parent, values: List[str], **kwargs) -> ttk.Combobox:
        """Create a combobox for emoji selection"""
        combo = ttk.Combobox(parent, values=values, style="Emoji.TCombobox", **kwargs)
        combo.configure(state="readonly")
        return combo
    
    def create_player_row(self, parent, player, on_delete: Callable = None) -> ttk.Frame:
        """Create a standardized player row"""
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill='x', pady=4, padx=5)
        
        if on_delete:
            delete_btn = tk.Button(row, text="✖", bg=CONST.COLOR_DANGER, fg="white",
                                 font=("Arial", 10, "bold"), width=3, relief="flat",
                                 command=lambda: on_delete(player))
            delete_btn.pack(side='left', padx=(0, 15))
        
        avatar_label = tk.Label(row, text=player.avatar, font=CONST.FONT_EMOJI, bg=CONST.COLOR_CARD)
        avatar_label.pack(side='left', padx=5)
        
        name_label = ttk.Label(row, text=player.name, style="Card.TLabel", font=CONST.FONT_MAIN)
        name_label.pack(side='left')
        
        return row


class AutoScrollCanvas(tk.Canvas):
    """Canvas with auto-scroll functionality"""
    
    def __init__(self, parent, **kwargs):
        bg = kwargs.pop('bg', CONST.COLOR_BG)
        super().__init__(parent, bg=bg, **kwargs)
        
        self.frame = ttk.Frame(self, style="TFrame")
        self.window_id = self.create_window((0, 0), window=self.frame, anchor="nw")
        
        self.frame.bind("<Configure>", self._on_frame_configure)
        self.bind("<Configure>", self._on_canvas_configure)
        
        self.scrolling = False
        self.scroll_direction = 1
        self.wait_counter = 0
        self.wait_max = 150
        self.current_y = 0.0
        self.scroll_step = 0.001
    
    def _on_frame_configure(self, event):
        self.configure(scrollregion=self.bbox("all"))
    
    def _on_canvas_configure(self, event):
        self.itemconfig(self.window_id, width=event.width)
    
    def set_speed(self, value: int):
        """Set scroll speed (1-10)"""
        self.scroll_step = 0.0002 + (value * 0.0005)
    
    def start_autoscroll(self):
        """Start auto-scrolling"""
        self.scrolling = True
        self._scroll_loop()
    
    def stop_autoscroll(self):
        """Stop auto-scrolling"""
        self.scrolling = False
    
    def _scroll_loop(self):
        """Main scroll loop"""
        if not self.scrolling:
            return
        
        start, end = self.yview()
        
        # Reset if at bottom
        if end - start >= 1.0:
            self.yview_moveto(0)
            self.current_y = 0.0
            self.after(1000, self._scroll_loop)
            return
        
        # Wait if needed
        if self.wait_counter > 0:
            self.wait_counter -= 1
        else:
            # Scroll
            if self.scroll_direction == 1:
                self.current_y += self.scroll_step
            else:
                self.current_y -= self.scroll_step
            
            self.yview_moveto(self.current_y)
            start, end = self.yview()
            
            # Change direction at boundaries
            if end >= 1.0 and self.scroll_direction == 1:
                self.scroll_direction = -1
                self.wait_counter = self.wait_max
                self.current_y = 1.0 - (end - start)
            elif start <= 0.0 and self.scroll_direction == -1:
                self.scroll_direction = 1
                self.wait_counter = self.wait_max
                self.current_y = 0.0
        
        self.after(30, self._scroll_loop)


class ScrollingTicker(tk.Canvas):
    """Scrolling ticker for events/messages"""
    
    def __init__(self, master, **kwargs):
        bg = kwargs.pop('bg', CONST.COLOR_DANGER)
        fg = kwargs.pop('fg', 'white')
        font = kwargs.pop('font', ("Helvetica", 14))
        height = kwargs.pop('height', 40)
        
        super().__init__(master, bg=bg, highlightthickness=0, height=height, **kwargs)
        
        self.text_id = self.create_text(0, 0, text="", fill=fg, font=font, anchor="w")
        self.scroll_speed = 2
        self.animating = True
        
        self.animate()
    
    def set_speed(self, value: int):
        """Set scroll speed"""
        self.scroll_speed = value
    
    def set_text(self, text: str):
        """Set ticker text"""
        self.itemconfig(self.text_id, text=text)
        self.coords(self.text_id, self.winfo_width() + 20, self.winfo_height() / 2)
    
    def animate(self):
        """Animation loop"""
        if not self.animating:
            return
        
        x, y = self.coords(self.text_id) or (0, 0)
        bbox = self.bbox(self.text_id)
        text_width = bbox[2] - bbox[0] if bbox else 0
        canvas_width = self.winfo_width()
        
        # Center text if it fits
        if text_width < canvas_width:
            self.coords(self.text_id, (canvas_width - text_width) / 2, self.winfo_height() / 2)
        else:
            # Scroll text
            new_x = x - self.scroll_speed
            if new_x + text_width < 0:
                new_x = canvas_width + 20
            self.coords(self.text_id, new_x, self.winfo_height() / 2)
        
        self.after(20, self.animate)


class ToolTip:
    """Tooltip for widgets"""
    
    def __init__(self, widget: tk.Widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)
    
    def show_tip(self, event=None):
        """Show tooltip"""
        if self.tip_window or not self.text:
            return
        
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 20
        
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        
        label = tk.Label(tw, text=self.text, justify="left",
                        background="#ffffe0", relief="solid", borderwidth=1)
        label.pack()
    
    def hide_tip(self, event=None):
        """Hide tooltip"""
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


class ResponsiveGrid:
    """Responsive grid layout helper"""
    
    def __init__(self, parent, min_width: int = 300):
        self.parent = parent
        self.min_width = min_width
        self.widgets = []
        self.current_columns = 1
        
        self.parent.bind("<Configure>", self._on_resize)
    
    def add_widget(self, widget: tk.Widget, row: int, column: int):
        """Add widget to grid"""
        self.widgets.append((widget, row, column))
    
    def _on_resize(self, event):
        """Handle window resize"""
        width = event.width
        new_columns = self._calculate_columns(width)
        
        if new_columns != self.current_columns:
            self.current_columns = new_columns
            self._rearrange_grid()
    
    def _calculate_columns(self, width: int) -> int:
        """Calculate number of columns based on width"""
        if width > 1200:
            return 4
        elif width > 800:
            return 3
        elif width > 500:
            return 2
        return 1
    
    def _rearrange_grid(self):
        """Rearrange widgets in grid"""
        for widget, _, _ in self.widgets:
            widget.grid_forget()
        
        for idx, (widget, _, _) in enumerate(self.widgets):
            row = idx // self.current_columns
            column = idx % self.current_columns
            widget.grid(row=row, column=column, sticky="nsew", padx=10, pady=10)
        
        # Configure grid weights
        for col in range(self.current_columns):
            self.parent.grid_columnconfigure(col, weight=1)