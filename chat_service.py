from datetime import datetime
from typing import Dict, List, Any

from exceptions import NoDocumentsError
from models import ChatMessage, ChatResponse
from vector_store_manager import PersistentVectorStoreManager


class ChatService:
    def __init__(self, vector_store_manager: PersistentVectorStoreManager):
        self.vector_store_manager = vector_store_manager
        self.chat_sessions: Dict[str, List[Dict[str, Any]]] = {}

    def process_chat_message(self, chat_message: ChatMessage) -> ChatResponse:
        """Process chat message and return response."""
        if not self.vector_store_manager.is_ready():
            raise NoDocumentsError()

        # Query the vector store
        result = self.vector_store_manager.query(chat_message.message)

        # Store conversation history
        self._store_conversation(
            chat_message.session_id,
            chat_message.message,
            result['response'],
            result['sources']
        )

        return ChatResponse(
            response=result['response'],
            sources=result['sources'],
            session_id=chat_message.session_id,
            timestamp=datetime.now()
        )

    def _store_conversation(self, session_id: str, user_message: str,
                            ai_response: str, sources: List[str]):
        """Store conversation in session history."""
        if session_id not in self.chat_sessions:
            self.chat_sessions[session_id] = []

        self.chat_sessions[session_id].append({
            'user': user_message,
            'ai': ai_response,
            'timestamp': datetime.now(),
            'sources': sources
        })
