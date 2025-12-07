"""
Memory and State Management for SOAP Agent
Handles conversation history and session persistence between
human user (clinician) and agent
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import json
import os
from datetime import datetime
from pathlib import Path


@dataclass
class Message:
    """Single message in conversation history"""
    role: str  # 'user' or 'agent'
    content: str
    timestamp: str

    def to_dict(self) -> Dict:
        return asdict(self)


class ConversationMemory:
    """Manages conversation history and state for a SOAP note session"""

    """For particular session, stores the messages exchanged + metadata"""
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.messages: List[Message] = []
        self.metadata: Dict = {
            'created_at': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat(),
            'raw_notes': None
        }
        self.session_dir = Path('data/sessions')
        self.session_dir.mkdir(parents=True, exist_ok=True)

    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat()
        )
        self.messages.append(message)
        self.metadata['last_updated'] = datetime.now().isoformat()

    def add_user_message(self, content: str):
        """add user message"""
        self.add_message('user', content)

    def add_agent_message(self, content: str):
        """add agent message"""
        self.add_message('agent', content)

    def get_conversation_history(self) -> List[Dict]:
        """Get all messages as list of dicts"""
        return [msg.to_dict() for msg in self.messages]

    def get_formatted_history(self) -> str:
        """Get conversation history formatted as a string"""
        lines = []
        for msg in self.messages:
            role_label = "CLINICIAN" if msg.role == "user" else "AGENT"
            lines.append(f"[{role_label}]: {msg.content}")
        return "\n\n".join(lines)

    def set_raw_notes(self, raw_notes: str):
        """Store the initial raw notes from clinician"""
        self.metadata['raw_notes'] = raw_notes
        self.metadata['last_updated'] = datetime.now().isoformat()

    def get_raw_notes(self) -> Optional[str]:
        """Retrieve the original raw notes"""
        return self.metadata.get('raw_notes')

    def save(self):
        """Persist conversation memory to disk"""
        session_file = self.session_dir / f"{self.session_id}.json"

        data = {
            'session_id': self.session_id,
            'messages': [msg.to_dict() for msg in self.messages],
            'metadata': self.metadata
        }

        with open(session_file, 'w') as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load(cls, session_id: str) -> Optional['ConversationMemory']:
        """Load a saved conversation session from disk"""
        session_file = Path('data/sessions') / f"{session_id}.json"

        if not session_file.exists():
            return None

        with open(session_file, 'r') as f:
            data = json.load(f)

        memory = cls(session_id)
        memory.metadata = data['metadata']
        memory.messages = [
            Message(**msg_data) for msg_data in data['messages']
        ]

        return memory

    @classmethod
    def list_sessions(cls) -> List[str]:
        """List all saved session IDs"""
        session_dir = Path('data/sessions')
        if not session_dir.exists():
            return []

        return [f.stem for f in session_dir.glob('*.json')]

    def delete(self):
        """Delete this session from disk"""
        session_file = self.session_dir / f"{self.session_id}.json"
        if session_file.exists():
            os.remove(session_file)

    def get_context_for_llm(self, max_messages: int = 10) -> List[Dict[str, str]]:
        """
        Get recent conversation history formatted for LLM
        Returns list of {role, content} dicts
        """
        recent_messages = self.messages[-max_messages:] if len(self.messages) > max_messages else self.messages

        # Format for Gemini API (uses 'user' and 'model' roles)
        formatted = []
        for msg in recent_messages:
            formatted.append({
                'role': 'user' if msg.role == 'user' else 'model',
                'parts': [msg.content]
            })

        return formatted

    def summarize(self) -> str:
        """Generate a brief summary of the session"""
        return f"""
Session ID: {self.session_id}
Created: {self.metadata['created_at']}
Last Updated: {self.metadata['last_updated']}
Messages: {len(self.messages)}
Has Raw Notes: {'Yes' if self.metadata.get('raw_notes') else 'No'}
        """.strip()