"""
营销活动API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.campaign import Campaign, CampaignType, CampaignStatus
from pydantic import BaseModel

router = APIRouter()


class CampaignCreate(BaseModel):
    """创建营销活动请求模型"""
    name: str
    type: str
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignResponse(BaseModel):
    """营销活动响应模型"""
    id: int
    name: str
    type: str
    status: str
    sent_count: int
    opened_count: int
    clicked_count: int
    conversion_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[CampaignResponse])
async def list_campaigns(
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取营销活动列表"""
    query = db.query(Campaign)
    
    if status:
        query = query.filter(Campaign.status == status)
    
    campaigns = query.order_by(Campaign.created_at.desc()).offset(skip).limit(limit).all()
    return campaigns


@router.post("/", response_model=CampaignResponse)
async def create_campaign(campaign_data: CampaignCreate, db: Session = Depends(get_db)):
    """创建营销活动"""
    try:
        campaign = Campaign(
            name=campaign_data.name,
            type=CampaignType(campaign_data.type),
            status=CampaignStatus.DRAFT,
            description=campaign_data.description,
            start_date=campaign_data.start_date,
            end_date=campaign_data.end_date
        )
        
        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        
        return campaign
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{campaign_id}/launch")
async def launch_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """启动营销活动"""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="营销活动不存在")
    
    campaign.status = CampaignStatus.RUNNING
    db.commit()
    
    return {"message": "营销活动已启动"}