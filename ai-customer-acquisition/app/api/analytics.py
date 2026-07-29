"""
数据分析API
"""
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard_summary(db: Session = Depends(get_db)):
    """获取仪表盘汇总数据"""
    service = AnalyticsService(db)
    data = await service.get_dashboard_summary()
    return data


@router.get("/leads")
async def get_lead_analytics(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """获取线索分析数据"""
    service = AnalyticsService(db)
    data = await service.get_lead_analytics(start_date, end_date)
    return data


@router.get("/customers")
async def get_customer_analytics(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """获取客户分析数据"""
    service = AnalyticsService(db)
    data = await service.get_customer_analytics(start_date, end_date)
    return data


@router.get("/campaigns/{campaign_id}")
async def get_campaign_analytics(
    campaign_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """获取营销活动分析数据"""
    service = AnalyticsService(db)
    data = await service.get_campaign_analytics(campaign_id)
    return data


@router.get("/funnel")
async def get_funnel_analytics(db: Session = Depends(get_db)):
    """获取漏斗分析数据"""
    service = AnalyticsService(db)
    data = await service.get_funnel_analytics()
    return data


@router.get("/customers/{customer_id}/profile")
async def build_customer_profile(customer_id: int, db: Session = Depends(get_db)):
    """构建客户画像"""
    service = AnalyticsService(db)
    profile = await service.build_customer_profile(customer_id)
    return profile