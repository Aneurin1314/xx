"""
内容生成API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ai_content_generator import AIContentGenerator
from pydantic import BaseModel

router = APIRouter()


class ContentGenerateRequest(BaseModel):
    """内容生成请求模型"""
    content_type: str
    recipient_name: Optional[str] = None
    company: Optional[str] = None
    purpose: Optional[str] = None
    platform: Optional[str] = None
    topic: Optional[str] = None


@router.post("/generate")
async def generate_content(request: ContentGenerateRequest):
    """生成营销内容"""
    generator = AIContentGenerator()
    
    if request.content_type == "email":
        content = await generator.generate_email_content(
            recipient_name=request.recipient_name or "客户",
            company=request.company or "贵公司",
            purpose=request.purpose or "介绍产品"
        )
    elif request.content_type == "wechat":
        content = await generator.generate_wechat_content(
            recipient_name=request.recipient_name or "朋友",
            purpose=request.purpose or "产品介绍"
        )
    elif request.content_type == "social_post":
        content = await generator.generate_social_post(
            platform=request.platform or "weibo",
            topic=request.topic or "AI技术",
            target_audience="企业用户"
        )
    else:
        content = {"message": "不支持的内容类型"}
    
    return content


@router.post("/optimize")
async def optimize_content(content: str, goal: str = "conversion"):
    """优化内容"""
    generator = AIContentGenerator()
    result = await generator.optimize_content(content, goal)
    return result


@router.post("/ab-test")
async def ab_test_content(content_a: str, content_b: str, metric: str = "click_rate"):
    """A/B测试内容"""
    generator = AIContentGenerator()
    result = await generator.a_b_test_content(content_a, content_b, metric)
    return result