"""
API路由包
"""
from fastapi import APIRouter
from app.api.leads import router as leads_router
from app.api.customers import router as customers_router
from app.api.campaigns import router as campaigns_router
from app.api.followups import router as followups_router
from app.api.analytics import router as analytics_router
from app.api.content import router as content_router

api_router = APIRouter()

# 注册各个子路由
api_router.include_router(leads_router, prefix="/leads", tags=["leads"])
api_router.include_router(customers_router, prefix="/customers", tags=["customers"])
api_router.include_router(campaigns_router, prefix="/campaigns", tags=["campaigns"])
api_router.include_router(followups_router, prefix="/followups", tags=["followups"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
api_router.include_router(content_router, prefix="/content", tags=["content"])