import datetime
import os
import json

from typing import List, Dict, Any, Optional

# --- 1. Message Hierarchy (The Product for Factory) ---

class Message:
    def __init__(self, sender: str, content: str, timestamp: str):
        self.sender = sender
        self.content = content
        self.timestamp = timestamp
        self.id = id(self) 

    def get_display_content(self) -> str:
        return f"{self.sender}: {self.content}"

class TextMessage(Message):
    def __init__(self, sender: str, content: str, timestamp: str):
        super().__init__(sender, content, timestamp)
        self.type = "text"

class SystemMessage(Message):
    def __init__(self, content: str, timestamp: str):
        super().__init__("System", content, timestamp)
        self.type = "system"

    def get_display_content(self) -> str:

        return f"*** {self.content} ***"


# --- 2. MessageFactory (The Factory Pattern) ---

class MessageFactory:
    @staticmethod
    def create_message(message_type: str, content: str, sender: str = None, **kwargs) -> Message:
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")

        if message_type == "text" and sender:
            return TextMessage(sender=sender, content=content, timestamp=timestamp)
        
        elif message_type == "system":
            return SystemMessage(content=content, timestamp=timestamp)
        
        else:
            raise ValueError(f"Unknown message type or missing sender for type '{message_type}'")

# --- 3. ChatSession (The Complex Product for Builder) ---

class ChatSession:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.participants = []
        self.history = []
        self.settings = {} 

    def add_participant(self, user_id: str):
        self.participants.append(user_id)

    def add_message_to_history(self, message: Message):
        self.history.append(message)

# --- 4. ChatSessionBuilder (The Builder Pattern) ---

class ChatSessionBuilder:
    def __init__(self, session_id: str):
        self.session = ChatSession(session_id)
        
    def set_participants(self, participants: list):
        for p in participants:
            self.session.add_participant(p)
        return self 

    def load_history(self, history_data: list = None):
        if history_data:
            self.session.history.extend(history_data)
        return self

    def set_settings(self, settings: dict):
        self.session.settings.update(settings)
        return self

    def build(self) -> ChatSession:
        return self.session

# --- 5. Observer Pattern Interfaces ---

class Observer:
    def update(self, event_type: str, data: dict):
        raise NotImplementedError("Subclasses must implement update method.")

class Subject:
    def __init__(self):
        self._observers = []

    def register_observer(self, observer: Observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def notify_observers(self, event_type: str, data: dict):
        for observer in self._observers:
            observer.update(event_type, data)


# --- 6. ChatEngine (Singleton and Subject) ---

class ChatEngine(Subject):
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._is_initialized = False
        return cls._instance

    def __init__(self):
        if self._is_initialized:
            return

        super().__init__() 
        self.sessions = {}
        self.current_user = "UserA (You)"
        self.load_sessions()
        self._is_initialized = True

    def load_sessions(self):
        base_dir = "data/sessions"
        os.makedirs(base_dir, exist_ok=True)
        pass

    def create_new_session(self, session_id: str, participants: list) -> ChatSession:
        builder = ChatSessionBuilder(session_id)
        session = builder.set_participants(participants).build()
        self.sessions[session_id] = session
        
        system_msg = MessageFactory.create_message("system", f"Chat started with {', '.join(participants)}")
        self.send_message(session_id, system_msg)
        
        return session
    
    def send_message(self, session_id: str, message: Message):
        if session_id not in self.sessions:
            raise ValueError("Session not found.")
            
        session = self.sessions[session_id]
        session.add_message_to_history(message)
        
        self.notify_observers("new_message", {
            'session_id': session_id,
            'message': message 
        })


# --- 7. Decorator Pattern ---

class MessageDecorator(Message):
    def __init__(self, message: Message):
        self._wrapped_message = message
        super().__init__(message.sender, message.content, message.timestamp)

    def get_display_content(self) -> str:
        return self._wrapped_message.get_display_content()

class StyleInfoDecorator(MessageDecorator):
    def __init__(self, message: Message, style_tag: str):
        super().__init__(message)
        self.style_tag = style_tag

    def get_display_content(self) -> str:
        original_content = self._wrapped_message.get_display_content()
        # Content ke gird tag info lagao
        return f"<{self.style_tag}>{original_content}"

class ReadStatusDecorator(MessageDecorator):
    def get_display_content(self) -> str:
        original_content = self._wrapped_message.get_display_content()
        return f"{original_content} (Read)"