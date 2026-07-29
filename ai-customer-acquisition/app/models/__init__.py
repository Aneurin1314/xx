"""
数据模型包
"""
from app.models.user import User
from app.models.lead import Lead, LeadSource, LeadStatus
from app.models.customer import Customer
from app.models.followup import FollowUp, FollowUpType, FollowUpStatus
from app.models.campaign import Campaign, CampaignType, CampaignStatus
from app.models.content import Content, ContentType
from app.models.analytics import Analytics, AnalyticsType

__all__ = [
    "User",
    "Lead", "LeadSource", "LeadStatus",
    "Customer",
    "FollowUp", "FollowUpType", "FollowUpStatus",
    "Campaign", "CampaignType", "CampaignStatus",
    "Content", "ContentType",
    "Analytics", "AnalyticsType"
]