"""
Event dispatcher for decoupled communication
"""
from typing import Dict, List, Callable, Any
from enum import Enum


class EventType(str, Enum):
    """Event types for the dispatcher"""
    # UI Events
    UI_UPDATE_REQUESTED = "ui_update_requested"
    TAB_CHANGED = "tab_changed"
    WINDOW_RESIZED = "window_resized"
    
    # Model Events (forwarded from TournamentState)
    PLAYER_ADDED = "player_added"
    PLAYER_REMOVED = "player_removed"
    TOURNAMENT_STARTED = "tournament_started"
    ROUND_STARTED = "round_started"
    ROUND_COMPLETED = "round_completed"
    PLAYER_ELIMINATED = "player_eliminated"
    LIFE_CHANGED = "life_changed"
    
    # Application Events
    LANGUAGE_CHANGED = "language_changed"
    SETTINGS_CHANGED = "settings_changed"
    AUTOSAVE_CHANGED = "autosave_changed"
    PRESENTER_OPENED = "presenter_opened"
    PRESENTER_CLOSED = "presenter_closed"


class EventDispatcher:
    """Central event dispatcher for decoupled communication"""
    
    def __init__(self):
        self._listeners: Dict[EventType, List[Callable[[Any], None]]] = {}
    
    def register(self, event_type: EventType, callback: Callable[[Any], None]) -> None:
        """Register a callback for an event type"""
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        
        if callback not in self._listeners[event_type]:
            self._listeners[event_type].append(callback)
    
    def unregister(self, event_type: EventType, callback: Callable[[Any], None]) -> None:
        """Unregister a callback"""
        if event_type in self._listeners and callback in self._listeners[event_type]:
            self._listeners[event_type].remove(callback)
    
    def emit(self, event_type: EventType, data: Any = None) -> None:
        """Emit an event to all registered listeners"""
        if event_type in self._listeners:
            for callback in self._listeners[event_type]:
                try:
                    callback(data)
                except Exception as e:
                    print(f"Error in event handler for {event_type}: {e}")
    
    def clear(self, event_type: EventType = None) -> None:
        """Clear listeners for an event type or all events"""
        if event_type:
            self._listeners[event_type] = []
        else:
            self._listeners.clear()