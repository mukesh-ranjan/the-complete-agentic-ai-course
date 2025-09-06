"""
Lab 1: Conversation Memory System
Manages conversation history and context for the agent.
"""

from typing import List, Dict, Any
from datetime import datetime

class ConversationMemory:
    """Manages conversation history and context for the agent."""
    
    def __init__(self, max_size: int = None):
        """Initialize memory with optional size limit."""
        from utils.config import Config
        self.max_size = max_size or Config.MAX_MEMORY_SIZE
        self.messages: List[Dict[str, Any]] = []
        self.context: Dict[str, Any] = {}
    
    def add_message(self, role: str, content: str, metadata: Dict = None):
        """Add a message to conversation history."""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.messages.append(message)
        
        # Trim messages if exceeding max size
        if len(self.messages) > self.max_size:
            # Keep system message and trim from the beginning
            system_messages = [m for m in self.messages if m["role"] == "system"]
            other_messages = [m for m in self.messages if m["role"] != "system"]
            
            # Keep latest messages
            keep_count = self.max_size - len(system_messages)
            self.messages = system_messages + other_messages[-keep_count:]
    
    def get_messages(self) -> List[Dict[str, Any]]:
        """Get all messages formatted for OpenAI API."""
        formatted_messages = []
        
        for m in self.messages:
            message = {"role": m["role"], "content": m["content"]}
            
            # Handle assistant messages with tool calls
            if m["role"] == "assistant" and "tool_calls" in m.get("metadata", {}):
                message["tool_calls"] = m["metadata"]["tool_calls"]
            
            # Handle tool messages
            if m["role"] == "tool":
                message["tool_call_id"] = m["metadata"]["tool_call_id"]
                message["name"] = m["metadata"]["tool_name"]
            
            formatted_messages.append(message)
        
        return formatted_messages
    
    def update_context(self, key: str, value: Any):
        """Update context information."""
        self.context[key] = value
    
    def get_context(self) -> Dict[str, Any]:
        """Get current context."""
        return self.context.copy()
    
    def clear(self):
        """Clear conversation history and context."""
        self.messages = []
        self.context = {}
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the conversation for debugging."""
        return f"Messages: {len(self.messages)}, Context keys: {list(self.context.keys())}"
