"""
线索模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, JSON, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class LeadSource(str, enum.Enum):
    """线索来源枚举"""
    WEBSITE = "website"
    WECHAT = "wechat"
    WEIBO = "weibo"
    DOUYIN = "douyin"
    EMAIL = "email"
    SEO = "seo"
    SOCIAL_MEDIA = "social_media"
    REFERRAL = "referral"
    ADVERTISEMENT = "advertisement"
    OTHER = "other"


class LeadStatus(str, enum.Enum):
    """线索状态枚举"""
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    WON = "won"
    LOST = "lost"
    ARCHIVED = "archived"


class Lead(Base):
    """线索表"""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    name = Column(String(100), nullable=False)
    email = Column(String(100), index=True)
    phone = Column(String(20), index=True)
    company = Column(String(100))
    position = Column(String(50))
    
    # 线索信息
    source = Column(SQLEnum(LeadSource), index=True)
    status = Column(SQLEnum(LeadStatus), default=LeadStatus.NEW, index=True)
    score = Column(Integer, default=0)  # 线索评分 0-100
    
    # 详细信息
    industry = Column(String(50))
    company_size = Column(String(20))
    location = Column(String(100))
    website = Column(String(255))
    
    # 需求信息
    requirements = Column(Text)
    budget = Column(Numeric(10, 2))
    timeline = Column(String(50))
    
    # 元数据
    tags = Column(JSON)  # 标签列表
    custom_fields = Column(JSON)  # 自定义字段
    utm_source = Column(String(50))
    utm_medium = Column(String(50))
    utm_campaign = Column(String(50))
    
    # 跟踪信息
    first_contact = Column(DateTime(timezone=True))
    last_contact = Column(DateTime(timezone=True))
    next_follow_up = Column(DateTime(timezone=True))
    follow_up_count = Column(Integer, default=0)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    converted_at = Column(DateTime(timezone=True))
    
    # 关系
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="leads")
    customer = relationship("Customer", back_populates="lead", uselist=False)
    followups = relationship("FollowUp", back_populates="lead")
    
    def __repr__(self):
        return f"<Lead(id={self.id}, name='{self.name}', status='{self.status}')>"