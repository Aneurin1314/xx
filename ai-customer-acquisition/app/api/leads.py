"""
线索管理API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.lead import Lead, LeadSource, LeadStatus
from app.services.social_media_collector import SocialMediaCollector
from app.services.seo_collector import SEOCollector
from app.services.email_collector import EmailCollector
from app.services.wechat_collector import WeChatCollector
from pydantic import BaseModel

router = APIRouter()


class LeadCreate(BaseModel):
    """创建线索请求模型"""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    position: Optional[str] = None
    source: Optional[str] = "other"
    industry: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    requirements: Optional[str] = None
    tags: Optional[List[str]] = []


class LeadUpdate(BaseModel):
    """更新线索请求模型"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    position: Optional[str] = None
    status: Optional[str] = None
    score: Optional[int] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    requirements: Optional[str] = None
    tags: Optional[List[str]] = None


class LeadResponse(BaseModel):
    """线索响应模型"""
    id: int
    name: str
    email: Optional[str]
    phone: Optional[str]
    company: Optional[str]
    position: Optional[str]
    source: str
    status: str
    score: int
    industry: Optional[str]
    location: Optional[str]
    website: Optional[str]
    requirements: Optional[str]
    tags: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[LeadResponse])
async def list_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    source: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取线索列表"""
    query = db.query(Lead)
    
    if status:
        query = query.filter(Lead.status == status)
    
    if source:
        query = query.filter(Lead.source == source)
    
    if search:
        query = query.filter(
            (Lead.name.ilike(f"%{search}%")) |
            (Lead.email.ilike(f"%{search}%")) |
            (Lead.company.ilike(f"%{search}%"))
        )
    
    leads = query.order_by(Lead.created_at.desc()).offset(skip).limit(limit).all()
    return leads


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """获取单个线索详情"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    return lead


@router.post("/", response_model=LeadResponse)
async def create_lead(lead_data: LeadCreate, db: Session = Depends(get_db)):
    """创建新线索"""
    try:
        source_map = {
            "website": LeadSource.WEBSITE,
            "wechat": LeadSource.WECHAT,
            "weibo": LeadSource.WEIBO,
            "douyin": LeadSource.DOUYIN,
            "email": LeadSource.EMAIL,
            "seo": LeadSource.SEO,
            "social_media": LeadSource.SOCIAL_MEDIA,
            "referral": LeadSource.REFERRAL,
            "advertisement": LeadSource.ADVERTISEMENT,
            "other": LeadSource.OTHER
        }
        
        lead = Lead(
            name=lead_data.name,
            email=lead_data.email,
            phone=lead_data.phone,
            company=lead_data.company,
            position=lead_data.position,
            source=source_map.get(lead_data.source, LeadSource.OTHER),
            status=LeadStatus.NEW,
            industry=lead_data.industry,
            location=lead_data.location,
            website=lead_data.website,
            requirements=lead_data.requirements,
            tags=lead_data.tags,
            first_contact=datetime.now()
        )
        
        db.add(lead)
        db.commit()
        db.refresh(lead)
        
        return lead
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(lead_id: int, lead_data: LeadUpdate, db: Session = Depends(get_db)):
    """更新线索"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    
    update_data = lead_data.dict(exclude_unset=True)
    
    if "status" in update_data:
        status_map = {
            "new": LeadStatus.NEW,
            "contacted": LeadStatus.CONTACTED,
            "qualified": LeadStatus.QUALIFIED,
            "proposal": LeadStatus.PROPOSAL,
            "negotiation": LeadStatus.NEGOTIATION,
            "won": LeadStatus.WON,
            "lost": LeadStatus.LOST,
            "archived": LeadStatus.ARCHIVED
        }
        update_data["status"] = status_map.get(update_data["status"], lead.status)
    
    for key, value in update_data.items():
        setattr(lead, key, value)
    
    db.commit()
    db.refresh(lead)
    
    return lead


@router.delete("/{lead_id}")
async def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    """删除线索"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    
    db.delete(lead)
    db.commit()
    
    return {"message": "线索已删除"}


@router.post("/collect")
async def collect_leads(
    keywords: List[str],
    sources: List[str] = ["social_media", "seo", "email", "wechat"],
    max_results: int = 50,
    db: Session = Depends(get_db)
):
    """自动收集线索"""
    collected_leads = []
    
    for source in sources:
        if source == "social_media":
            collector = SocialMediaCollector(db, platform="weibo")
            leads_data = await collector.collect(keywords, max_results)
            leads = await collector.batch_create_leads(leads_data)
            collected_leads.extend(leads)
        
        elif source == "seo":
            collector = SEOCollector(db)
            leads_data = await collector.collect(keywords, max_results)
            leads = await collector.batch_create_leads(leads_data)
            collected_leads.extend(leads)
        
        elif source == "email":
            collector = EmailCollector(db)
            leads_data = await collector.collect(keywords, max_results)
            leads = await collector.batch_create_leads(leads_data)
            collected_leads.extend(leads)
        
        elif source == "wechat":
            collector = WeChatCollector(db)
            leads_data = await collector.collect(keywords, max_results)
            leads = await collector.batch_create_leads(leads_data)
            collected_leads.extend(leads)
    
    return {
        "message": f"成功收集 {len(collected_leads)} 条线索",
        "leads_count": len(collected_leads),
        "sources": sources
    }