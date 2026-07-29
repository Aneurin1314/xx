"""
跟进记录模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class FollowUpType(str, enum.Enum):
    """跟进类型枚举"""
    EMAIL = "email"
    PHONE = "phone"
    WECHAT = "wechat"
    MEETING = "meeting"
    VIDEO_CALL = "video_call"
    OTHER = "other"


class FollowUpStatus(str, enum.Enum):
    """跟进状态枚举"""
    PLANNED = "planned"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"
    NO_RESPONSE = "no_response"


class FollowUp(Base):
    """跟进记录表"""
    __tablename__ = "followups"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 跟进信息
    type = Column(SQLEnum(FollowUpType), index=True)
    status = Column(SQLEnum(FollowUpStatus), default=FollowUpStatus.PLANNED, index=True)
    subject = Column(String(200), nullable=False)
    content = Column(Text)
    result = Column(Text)
    
    # 时间信息
    scheduled_at = Column(DateTime(timezone=True), index=True)
    completed_at = Column(DateTime(timezone=True))
    duration_minutes = Column(Integer)  # 持续时间（分钟）
    
    # AI辅助
    ai_suggested = Column(Integer, default=0)  # AI建议的跟进 0=否, 1=是
    ai_score = Column(Integer)  # AI评分 0-100
    ai_next_steps = Column(Text)  # AI建议的下一步
    
    # 元数据
    tags = Column(JSON)
    attachments = Column(JSON)  # 附件列表
    notes = Column(Text)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    lead_id = Column(Integer, ForeignKey("leads.id"), index=True)
    lead = relationship("Lead", back_populates="followups")
    customer_id = Column(Integer, ForeignKey("customers.id"), index=True)
    customer = relationship("Customer", back_populates="followups")
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="followups")
    
    def __repr__(self):
        return f"<FollowUp(id={self.id}, type='{self.type}', status='{self.status}')>"