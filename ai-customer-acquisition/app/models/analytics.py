"""
数据分析模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, JSON, Numeric
from sqlalchemy.sql import func
from app.database import Base
import enum


class AnalyticsType(str, enum.Enum):
    """分析类型枚举"""
    LEAD = "lead"
    CUSTOMER = "customer"
    CAMPAIGN = "campaign"
    CONTENT = "content"
    CHANNEL = "channel"
    REVENUE = "revenue"
    CONVERSION = "conversion"
    OTHER = "other"


class Analytics(Base):
    """数据分析表"""
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    type = Column(SQLEnum(AnalyticsType), index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # 数据维度
    date = Column(DateTime(timezone=True), index=True)
    period = Column(String(20))  # day, week, month, year
    dimension_1 = Column(String(100))  # 维度1（如渠道、来源等）
    dimension_2 = Column(String(100))  # 维度2（如地区、行业等）
    
    # 核心指标
    total_count = Column(Integer, default=0)
    new_count = Column(Integer, default=0)
    active_count = Column(Integer, default=0)
    conversion_count = Column(Integer, default=0)
    
    # 比率指标
    conversion_rate = Column(Numeric(5, 2), default=0)  # 转化率（百分比）
    engagement_rate = Column(Numeric(5, 2), default=0)  # 参与率（百分比）
    churn_rate = Column(Numeric(5, 2), default=0)  # 流失率（百分比）
    
    # 收入指标
    revenue = Column(Numeric(10, 2), default=0)
    cost = Column(Numeric(10, 2), default=0)
    profit = Column(Numeric(10, 2), default=0)
    
    # 详细数据
    metrics = Column(JSON)  # 自定义指标
    breakdown = Column(JSON)  # 数据分解
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Analytics(id={self.id}, type='{self.type}', name='{self.name}')>"