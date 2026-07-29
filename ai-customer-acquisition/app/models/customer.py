"""
客户模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum, ForeignKey, JSON, Numeric, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class CustomerType(str, enum.Enum):
    """客户类型枚举"""
    ENTERPRISE = "enterprise"
    SMB = "smb"
    INDIVIDUAL = "individual"


class CustomerStatus(str, enum.Enum):
    """客户状态枚举"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    CHURNED = "churned"
    PROSPECT = "prospect"


class Customer(Base):
    """客户表"""
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    name = Column(String(100), nullable=False)
    email = Column(String(100), index=True)
    phone = Column(String(20), index=True)
    company = Column(String(100))
    
    # 客户信息
    customer_type = Column(SQLEnum(CustomerType), default=CustomerType.INDIVIDUAL)
    status = Column(SQLEnum(CustomerStatus), default=CustomerStatus.ACTIVE, index=True)
    lifetime_value = Column(Numeric(10, 2), default=0)
    
    # 详细信息
    industry = Column(String(50))
    company_size = Column(String(20))
    location = Column(String(100))
    website = Column(String(255))
    
    # 联系信息
    address = Column(String(255))
    city = Column(String(50))
    province = Column(String(50))
    postal_code = Column(String(20))
    country = Column(String(50), default="中国")
    
    # 商业信息
    contract_start = Column(DateTime(timezone=True))
    contract_end = Column(DateTime(timezone=True))
    payment_terms = Column(String(50))
    credit_limit = Column(Numeric(10, 2), default=0)
    
    # 偏好设置
    preferred_contact_method = Column(String(20))  # email, phone, wechat
    preferred_language = Column(String(10), default="zh")
    timezone = Column(String(50), default="Asia/Shanghai")
    
    # 元数据
    tags = Column(JSON)
    notes = Column(Text)
    custom_fields = Column(JSON)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_purchase = Column(DateTime(timezone=True))
    
    # 关系
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True)
    lead = relationship("Lead", back_populates="customer")
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="customers")
    followups = relationship("FollowUp", back_populates="customer")
    
    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', status='{self.status}')>"