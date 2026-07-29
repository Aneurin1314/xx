"""
营销活动模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, JSON, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class CampaignType(str, enum.Enum):
    """营销活动类型枚举"""
    EMAIL = "email"
    WECHAT = "wechat"
    SMS = "sms"
    SOCIAL_MEDIA = "social_media"
    WEBINAR = "webinar"
    CONTENT_MARKETING = "content_marketing"
    SEO = "seo"
    OTHER = "other"


class CampaignStatus(str, enum.Enum):
    """营销活动状态枚举"""
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Campaign(Base):
    """营销活动表"""
    __tablename__ = "campaigns"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    type = Column(SQLEnum(CampaignType), index=True)
    status = Column(SQLEnum(CampaignStatus), default=CampaignStatus.DRAFT, index=True)
    
    # 时间安排
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    scheduled_at = Column(DateTime(timezone=True))
    
    # 目标设置
    target_audience = Column(JSON)  # 目标受众配置
    target_count = Column(Integer, default=0)
    budget = Column(Numeric(10, 2), default=0)
    currency = Column(String(3), default="CNY")
    
    # 内容配置
    subject = Column(String(200))  # 邮件主题
    content = Column(Text)  # 内容（邮件正文、微信消息等）
    template_id = Column(Integer)  # 模板ID
    content_variants = Column(JSON)  # 内容变体（A/B测试）
    
    # 渠道配置
    channel_config = Column(JSON)  # 渠道特定配置
    auto_send = Column(Integer, default=0)  # 自动发送 0=否, 1=是
    send_frequency = Column(String(20))  # 发送频率: once, daily, weekly
    
    # AI配置
    ai_generated = Column(Integer, default=0)  # AI生成内容 0=否, 1=是
    ai_optimization = Column(Integer, default=0)  # AI优化 0=否, 1=是
    ai_personalization = Column(Integer, default=0)  # AI个性化 0=否, 1=是
    
    # 统计数据
    sent_count = Column(Integer, default=0)
    delivered_count = Column(Integer, default=0)
    opened_count = Column(Integer, default=0)
    clicked_count = Column(Integer, default=0)
    replied_count = Column(Integer, default=0)
    unsubscribed_count = Column(Integer, default=0)
    bounced_count = Column(Integer, default=0)
    conversion_count = Column(Integer, default=0)
    revenue = Column(Numeric(10, 2), default=0)
    
    # 元数据
    tags = Column(JSON)
    custom_fields = Column(JSON)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    published_at = Column(DateTime(timezone=True))
    
    # 关系
    creator_id = Column(Integer, ForeignKey("users.id"))
    creator = relationship("User", back_populates="campaigns")
    
    def __repr__(self):
        return f"<Campaign(id={self.id}, name='{self.name}', type='{self.type}', status='{self.status}')>"