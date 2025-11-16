"""
Database Models for Jarvis AI Assistant
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, 
    Boolean, Float, ForeignKey, JSON
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Conversation(Base):
    """Stores conversation sessions"""
    __tablename__ = 'conversations'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    title = Column(String(255))
    summary = Column(Text)
    total_messages = Column(Integer, default=0)
    
    # Relationships
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, session_id={self.session_id})>"


class Message(Base):
    """Stores individual messages in conversations"""
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey('conversations.id'), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Metadata
    tokens_used = Column(Integer)
    latency_ms = Column(Float)
    audio_duration = Column(Float)  # For voice messages
    
    # Tool usage tracking
    tools_used = Column(JSON)  # List of tools called in this message
    tool_results = Column(JSON)  # Results from tool calls
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self):
        return f"<Message(id={self.id}, role={self.role})>"


class Memory(Base):
    """Long-term memory storage for facts and preferences"""
    __tablename__ = 'memories'
    
    id = Column(Integer, primary_key=True)
    category = Column(String(50), nullable=False, index=True)  # 'fact', 'preference', 'skill'
    key = Column(String(255), nullable=False)
    value = Column(Text, nullable=False)
    importance = Column(Float, default=0.5)  # 0.0 to 1.0
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime, default=datetime.utcnow)
    access_count = Column(Integer, default=0)
    
    # Source tracking
    source_conversation_id = Column(Integer, ForeignKey('conversations.id'), nullable=True)
    
    def __repr__(self):
        return f"<Memory(id={self.id}, category={self.category}, key={self.key})>"


class ToolExecution(Base):
    """Logs all tool/MCP server executions"""
    __tablename__ = 'tool_executions'
    
    id = Column(Integer, primary_key=True)
    message_id = Column(Integer, ForeignKey('messages.id'), nullable=True)
    
    # Tool info
    tool_name = Column(String(100), nullable=False, index=True)
    tool_category = Column(String(50))  # 'system', 'web', 'search', etc.
    parameters = Column(JSON)
    
    # Execution details
    status = Column(String(20))  # 'success', 'error', 'timeout'
    result = Column(JSON)
    error_message = Column(Text)
    execution_time_ms = Column(Float)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<ToolExecution(id={self.id}, tool={self.tool_name}, status={self.status})>"


class UserPreference(Base):
    """User preferences and settings"""
    __tablename__ = 'user_preferences'
    
    id = Column(Integer, primary_key=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(JSON, nullable=False)
    description = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UserPreference(key={self.key})>"


class Document(Base):
    """Indexed documents for RAG"""
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True)
    filename = Column(String(255), nullable=False)
    filepath = Column(Text, nullable=False)
    file_type = Column(String(50))  # 'pdf', 'txt', 'md', 'code', etc.
    
    # Content
    content = Column(Text)
    summary = Column(Text)
    
    # Metadata
    size_bytes = Column(Integer)
    chunk_count = Column(Integer)
    
    # Timestamps
    indexed_at = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime)
    modified_at = Column(DateTime)
    
    # Vector DB reference
    vector_ids = Column(JSON)  # List of vector DB IDs for chunks
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename={self.filename})>"


class Task(Base):
    """Scheduled and ongoing tasks"""
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Task details
    task_type = Column(String(50))  # 'reminder', 'scheduled', 'recurring'
    status = Column(String(20), default='pending')  # 'pending', 'completed', 'failed'
    
    # Scheduling
    scheduled_for = Column(DateTime)
    completed_at = Column(DateTime)
    recurrence_rule = Column(String(100))  # Cron-like syntax
    
    # Action details
    action = Column(String(100))  # Tool/action to execute
    parameters = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Task(id={self.id}, title={self.title}, status={self.status})>"


class SystemLog(Base):
    """System-level logging for debugging and monitoring"""
    __tablename__ = 'system_logs'
    
    id = Column(Integer, primary_key=True)
    level = Column(String(20), nullable=False, index=True)  # 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    component = Column(String(100), nullable=False, index=True)
    message = Column(Text, nullable=False)
    
    # Additional context
    context = Column(JSON)
    exception = Column(Text)
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<SystemLog(id={self.id}, level={self.level}, component={self.component})>"