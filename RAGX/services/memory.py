"""
Conversational memory management for session tracking.
"""

from typing import List, Dict, Optional
import json
import os
from pathlib import Path
from datetime import datetime

from configs.settings import settings
from utils.logger import llm_logger


class ConversationMemory:
    """Manages conversation history for sessions."""
    
    def __init__(self, storage_dir: str = settings.chat_history_dir):
        """
        Initialize conversation memory.
        
        Args:
            storage_dir: Directory to store conversation history
        """
        self.storage_dir = storage_dir
        self.logger = llm_logger
        
        # Create storage directory
        Path(storage_dir).mkdir(parents=True, exist_ok=True)
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ) -> None:
        """
        Add message to conversation history.
        
        Args:
            session_id: Session identifier
            role: Message role (user/assistant)
            content: Message content
            metadata: Additional metadata
        """
        try:
            # Load existing history
            history = self._load_history(session_id)
            
            # Add message
            message = {
                "timestamp": datetime.utcnow().isoformat(),
                "role": role,
                "content": content,
                "metadata": metadata or {}
            }
            
            history.append(message)
            
            # Save history
            self._save_history(session_id, history)
            self.logger.debug(f"Added message to session {session_id}")
            
        except Exception as e:
            self.logger.error(f"Error adding message: {str(e)}")
    
    def get_history(
        self,
        session_id: str,
        limit: int = 10
    ) -> List[Dict]:
        """
        Get conversation history for session.
        
        Args:
            session_id: Session identifier
            limit: Maximum number of messages to return
            
        Returns:
            List of messages
        """
        try:
            history = self._load_history(session_id)
            return history[-limit:] if history else []
            
        except Exception as e:
            self.logger.error(f"Error getting history: {str(e)}")
            return []
    
    def clear_history(self, session_id: str) -> None:
        """
        Clear conversation history for session.
        
        Args:
            session_id: Session identifier
        """
        try:
            history_file = self._get_history_file(session_id)
            if os.path.exists(history_file):
                os.remove(history_file)
                self.logger.info(f"Cleared history for session {session_id}")
        except Exception as e:
            self.logger.error(f"Error clearing history: {str(e)}")
    
    def get_context_window(
        self,
        session_id: str,
        window_size: int = 5
    ) -> str:
        """
        Get context window of recent messages.
        
        Args:
            session_id: Session identifier
            window_size: Number of previous messages to include
            
        Returns:
            Formatted context string
        """
        try:
            history = self.get_history(session_id, limit=window_size)
            
            context_lines = []
            for msg in history:
                role = msg.get('role', 'unknown')
                content = msg.get('content', '')
                context_lines.append(f"{role}: {content}")
            
            return "\n".join(context_lines)
            
        except Exception as e:
            self.logger.error(f"Error getting context window: {str(e)}")
            return ""
    
    def _get_history_file(self, session_id: str) -> str:
        """Get file path for session history."""
        return os.path.join(self.storage_dir, f"{session_id}.json")
    
    def _load_history(self, session_id: str) -> List[Dict]:
        """Load conversation history from file."""
        history_file = self._get_history_file(session_id)
        
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Error loading history: {str(e)}")
                return []
        
        return []
    
    def _save_history(self, session_id: str, history: List[Dict]) -> None:
        """Save conversation history to file."""
        history_file = self._get_history_file(session_id)
        
        try:
            with open(history_file, 'w') as f:
                json.dump(history, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving history: {str(e)}")
    
    def get_session_summary(self, session_id: str) -> Dict:
        """Get summary statistics for a session."""
        try:
            history = self._load_history(session_id)
            
            user_messages = [m for m in history if m.get('role') == 'user']
            assistant_messages = [m for m in history if m.get('role') == 'assistant']
            
            return {
                "session_id": session_id,
                "total_messages": len(history),
                "user_messages": len(user_messages),
                "assistant_messages": len(assistant_messages),
                "created_at": history[0]['timestamp'] if history else None,
                "last_updated": history[-1]['timestamp'] if history else None
            }
            
        except Exception as e:
            self.logger.error(f"Error getting session summary: {str(e)}")
            return {}


class FeedbackCollector:
    """Collect user feedback on responses."""
    
    def __init__(self, storage_dir: str = "./feedback"):
        """Initialize feedback collector."""
        self.storage_dir = storage_dir
        self.logger = llm_logger
        Path(storage_dir).mkdir(parents=True, exist_ok=True)
    
    def save_feedback(
        self,
        session_id: str,
        message_index: int,
        rating: int,
        feedback_text: Optional[str] = None
    ) -> None:
        """
        Save feedback on a response.
        
        Args:
            session_id: Session ID
            message_index: Index of the message
            rating: Rating (1-5)
            feedback_text: Optional feedback text
        """
        try:
            feedback = {
                "timestamp": datetime.utcnow().isoformat(),
                "session_id": session_id,
                "message_index": message_index,
                "rating": rating,
                "feedback_text": feedback_text
            }
            
            feedback_file = os.path.join(self.storage_dir, f"{session_id}_feedback.json")
            
            # Load existing feedback
            feedbacks = []
            if os.path.exists(feedback_file):
                with open(feedback_file, 'r') as f:
                    feedbacks = json.load(f)
            
            feedbacks.append(feedback)
            
            # Save
            with open(feedback_file, 'w') as f:
                json.dump(feedbacks, f, indent=2)
            
            self.logger.info(f"Saved feedback: rating={rating}")
            
        except Exception as e:
            self.logger.error(f"Error saving feedback: {str(e)}")
