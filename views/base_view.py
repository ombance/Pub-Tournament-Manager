"""
Base view class with common functionality
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable, Any
from abc import ABC, abstractmethod

from utils.constants import CONST, EventType
from utils.event_dispatcher import EventDispatcher
from i18n.translator import Translator
from views.widgets import WidgetFactory


class BaseView(ABC):
    """Base class for all views"""
    
    def __init__(self, parent: tk.Widget, dispatcher: EventDispatcher, 
                 translator: Translator, widget_factory: WidgetFactory):
        self.parent = parent
        self.dispatcher = dispatcher
        self.translator = translator
        self.widget_factory = widget_factory
        
        self._bind_events()
    
    def _bind_events(self):
        """Bind event listeners"""
        self.dispatcher.register(EventType.LANGUAGE_CHANGED, self._on_language_changed)
        self.dispatcher.register(EventType.UI_UPDATE_REQUESTED, self._on_ui_update_requested)
    
    def _on_language_changed(self, lang_code: str):
        """Handle language change"""
        self.update_texts()
    
    def _on_ui_update_requested(self, data: Any = None):
        """Handle UI update request"""
        self.refresh()
    
    @abstractmethod
    def update_texts(self):
        """Update all texts for current language"""
        pass
    
    @abstractmethod
    def refresh(self):
        """Refresh view content"""
        pass
    
    def destroy(self):
        """Clean up view"""
        # Unregister from dispatcher
        self.dispatcher.unregister(EventType.LANGUAGE_CHANGED, self._on_language_changed)
        self.dispatcher.unregister(EventType.UI_UPDATE_REQUESTED, self._on_ui_update_requested)


class TabbedView(BaseView):
    """Base class for tabbed views"""
    
    def __init__(self, parent: tk.Widget, dispatcher: EventDispatcher,
                 translator: Translator, widget_factory: WidgetFactory):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self.notebook: Optional[ttk.Notebook] = None
        self.tabs: dict = {}
    
    def create_notebook(self):
        """Create notebook with tabs"""
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(expand=True, fill='both')
        
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
    
    def add_tab(self, name: str, view_class, **kwargs):
        """Add a tab to the notebook"""
        frame = ttk.Frame(self.notebook, style="Card.TFrame")
        view = view_class(frame, self.dispatcher, self.translator, 
                         self.widget_factory, **kwargs)
        
        self.notebook.add(frame, text=self.translator.get(name))
        self.tabs[name] = view
        
        return view
    
    def _on_tab_changed(self, event):
        """Handle tab change"""
        current_tab = self.notebook.select()
        if current_tab:
            tab_index = self.notebook.index(current_tab)
            self.dispatcher.emit(EventType.TAB_CHANGED, {"index": tab_index})
    
    def update_texts(self):
        """Update tab names"""
        if self.notebook:
            for i, (tab_name, _) in enumerate(self.tabs.items()):
                self.notebook.tab(i, text=self.translator.get(tab_name))
            
            for view in self.tabs.values():
                view.update_texts()
    
    def refresh(self):
        """Refresh all tabs"""
        for view in self.tabs.values():
            view.refresh()


class LazyTabView(BaseView):
    """Tab that only builds content when shown"""
    
    def __init__(self, parent: tk.Widget, dispatcher: EventDispatcher,
                 translator: Translator, widget_factory: WidgetFactory):
        super().__init__(parent, dispatcher, translator, widget_factory)
        
        self._is_built = False
        self._content_frame: Optional[tk.Widget] = None
    
    def show(self):
        """Show the tab (build content if not already built)"""
        if not self._is_built:
            self._build_content()
            self._is_built = True
        
        if self._content_frame:
            self._content_frame.pack(expand=True, fill='both')
    
    def hide(self):
        """Hide the tab"""
        if self._content_frame:
            self._content_frame.pack_forget()
    
    @abstractmethod
    def _build_content(self):
        """Build tab content (called once when first shown)"""
        pass
    
    def update_texts(self):
        """Update texts (implement in subclasses)"""
        pass
    
    def refresh(self):
        """Refresh content (implement in subclasses)"""
        pass