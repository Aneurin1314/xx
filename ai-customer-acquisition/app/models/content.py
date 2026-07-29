"""
营销内容模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base
import enum


class ContentType(str, enum.Enum):
    """内容类型枚举"""
    EMAIL = "email"
    WECHAT = "wechat"
    SOCIAL_POST = "social_post"
    BLOG = "blog"
    VIDEO_SCRIPT = "video_script"
    AD_COPY = "ad_copy"
    LANDING_PAGE = "landing_page"
    SMS = "sms"
    OTHER = "other"


class Content(Base):
    """营销内容表"""
    __tablename__ = "contents"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    title = Column(String(200), nullable=False)
    type = Column(SQLEnum(ContentType), index=True)
    
    # 内容
    content = Column(Text, nullable=False)
    subject = Column(String(200))  # 邮件主题
    preview = Column(String(500))  # 预览文本
    
    # AI相关
    ai_generated = Column(Integer, default=0)  # AI生成 0=否, 1=是
    ai_model = Column(String(50))  # 使用的AI模型
    ai_prompt = Column(Text)  # AI提示词
    ai_temperature = Column(Integer)  # AI温度参数
    
    # 性能数据
    views = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    engagement_rate = Column(Integer, default=0)  # 参与率（百分比）
    
    # 元数据
    tags = Column(JSON)
    metadata = Column(JSON)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Content(id={self.id}, title='{self.title}', type='{self.type}')>"