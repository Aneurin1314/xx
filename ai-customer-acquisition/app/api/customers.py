"""
客户管理API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.customer import Customer, CustomerType, CustomerStatus
from pydantic import BaseModel

router = APIRouter()


class CustomerCreate(BaseModel):
    """创建客户请求模型"""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    customer_type: Optional[str] = "individual"
    industry: Optional[str] = None
    location: Optional[str] = None


class CustomerResponse(BaseModel):
    """客户响应模型"""
    id: int
    name: str
    email: Optional[str]
    phone: Optional[str]
    company: Optional[str]
    customer_type: str
    status: str
    lifetime_value: float
    industry: Optional[str]
    location: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[CustomerResponse])
async def list_customers(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取客户列表"""
    query = db.query(Customer)
    
    if status:
        query = query.filter(Customer.status == status)
    
    customers = query.order_by(Customer.created_at.desc()).offset(skip).limit(limit).all()
    return customers


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """获取客户详情"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    return customer


@router.post("/", response_model=CustomerResponse)
async def create_customer(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    """创建客户"""
    try:
        customer = Customer(
            name=customer_data.name,
            email=customer_data.email,
            phone=customer_data.phone,
            company=customer_data.company,
            customer_type=CustomerType(customer_data.customer_type),
            status=CustomerStatus.ACTIVE,
            industry=customer_data.industry,
            location=customer_data.location
        )
        
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        return customer
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{customer_id}")
async def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """删除客户"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    
    db.delete(customer)
    db.commit()
    
    return {"message": "客户已删除"}