"""
跟进记录API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.followup import FollowUp, FollowUpType, FollowUpStatus
from app.services.followup_service import FollowUpService
from pydantic import BaseModel

router = APIRouter()


class FollowUpCreate(BaseModel):
    """创建跟进记录请求模型"""
    lead_id: Optional[int] = None
    customer_id: Optional[int] = None
    type: str
    subject: str
    content: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class FollowUpResponse(BaseModel):
    """跟进记录响应模型"""
    id: int
    type: str
    status: str
    subject: str
    scheduled_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[FollowUpResponse])
async def list_followups(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取跟进记录列表"""
    query = db.query(FollowUp)
    
    if status:
        query = query.filter(FollowUp.status == status)
    
    followups = query.order_by(FollowUp.scheduled_at).offset(skip).limit(limit).all()
    return followups


@router.post("/", response_model=FollowUpResponse)
async def create_followup(followup_data: FollowUpCreate, db: Session = Depends(get_db)):
    """创建跟进记录"""
    service = FollowUpService(db)
    
    followup = await service.create_followup(
        lead_id=followup_data.lead_id,
        customer_id=followup_data.customer_id,
        followup_type=FollowUpType(followup_data.type),
        subject=followup_data.subject,
        content=followup_data.content or "",
        scheduled_at=followup_data.scheduled_at
    )
    
    if not followup:
        raise HTTPException(status_code=500, detail="创建跟进记录失败")
    
    return followup


@router.post("/auto")
async def auto_followup(db: Session = Depends(get_db)):
    """自动跟进"""
    service = FollowUpService(db)
    followups = await service.auto_followup_leads()
    
    return {
        "message": f"已创建 {len(followups)} 个跟进任务",
        "count": len(followups)
    }