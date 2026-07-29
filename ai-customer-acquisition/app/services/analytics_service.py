"""
数据分析服务
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from loguru import logger

from app.models.lead import Lead, LeadSource, LeadStatus
from app.models.customer import Customer, CustomerStatus
from app.models.followup import FollowUp, FollowUpStatus
from app.models.campaign import Campaign, CampaignStatus
from app.models.analytics import Analytics, AnalyticsType


class AnalyticsService:
    """数据分析服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_lead_analytics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        group_by: str = "day"
    ) -> Dict:
        """获取线索分析数据"""
        logger.info(f"获取线索分析数据: {start_date} 到 {end_date}")
        
        try:
            # 默认查询最近30天
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # 总线索数
            total_leads = self.db.query(Lead).filter(
                Lead.created_at.between(start_date, end_date)
            ).count()
            
            # 新增线索数
            new_leads = self.db.query(Lead).filter(
                Lead.created_at.between(start_date, end_date),
                Lead.status == LeadStatus.NEW
            ).count()
            
            # 已转化线索数
            converted_leads = self.db.query(Lead).filter(
                Lead.created_at.between(start_date, end_date),
                Lead.status == LeadStatus.WON
            ).count()
            
            # 转化率
            conversion_rate = (converted_leads / total_leads * 100) if total_leads > 0 else 0
            
            # 按来源统计
            leads_by_source = {}
            for source in LeadSource:
                count = self.db.query(Lead).filter(
                    Lead.created_at.between(start_date, end_date),
                    Lead.source == source
                ).count()
                if count > 0:
                    leads_by_source[source.value] = count
            
            # 按状态统计
            leads_by_status = {}
            for status in LeadStatus:
                count = self.db.query(Lead).filter(
                    Lead.created_at.between(start_date, end_date),
                    Lead.status == status
                ).count()
                if count > 0:
                    leads_by_status[status.value] = count
            
            # 平均线索评分
            avg_score = self.db.query(func.avg(Lead.score)).filter(
                Lead.created_at.between(start_date, end_date)
            ).scalar() or 0
            
            return {
                "total_leads": total_leads,
                "new_leads": new_leads,
                "converted_leads": converted_leads,
                "conversion_rate": round(conversion_rate, 2),
                "leads_by_source": leads_by_source,
                "leads_by_status": leads_by_status,
                "average_score": round(float(avg_score), 2),
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "group_by": group_by
                }
            }
            
        except Exception as e:
            logger.error(f"获取线索分析数据失败: {str(e)}")
            return {}
    
    async def get_customer_analytics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict:
        """获取客户分析数据"""
        logger.info("获取客户分析数据")
        
        try:
            if not start_date:
                start_date = datetime.now() - timedelta(days=30)
            if not end_date:
                end_date = datetime.now()
            
            # 总客户数
            total_customers = self.db.query(Customer).count()
            
            # 活跃客户数
            active_customers = self.db.query(Customer).filter(
                Customer.status == CustomerStatus.ACTIVE
            ).count()
            
            # 新客户数
            new_customers = self.db.query(Customer).filter(
                Customer.created_at.between(start_date, end_date)
            ).count()
            
            # 流失客户数
            churned_customers = self.db.query(Customer).filter(
                Customer.status == CustomerStatus.CHURNED
            ).count()
            
            # 客户生命周期价值
            total_ltv = self.db.query(func.sum(Customer.lifetime_value)).scalar() or 0
            avg_ltv = float(total_ltv) / total_customers if total_customers > 0 else 0
            
            # 按客户类型统计
            customers_by_type = {}
            from app.models.customer import CustomerType
            for ctype in CustomerType:
                count = self.db.query(Customer).filter(
                    Customer.customer_type == ctype
                ).count()
                customers_by_type[ctype.value] = count
            
            return {
                "total_customers": total_customers,
                "active_customers": active_customers,
                "new_customers": new_customers,
                "churned_customers": churned_customers,
                "total_lifetime_value": float(total_ltv),
                "average_lifetime_value": round(avg_ltv, 2),
                "customers_by_type": customers_by_type,
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"获取客户分析数据失败: {str(e)}")
            return {}
    
    async def get_campaign_analytics(
        self,
        campaign_id: Optional[int] = None
    ) -> Dict:
        """获取营销活动分析数据"""
        logger.info(f"获取营销活动分析数据: {campaign_id}")
        
        try:
            if campaign_id:
                # 单个营销活动分析
                campaign = self.db.query(Campaign).filter(
                    Campaign.id == campaign_id
                ).first()
                
                if not campaign:
                    return {}
                
                # 计算转化率
                open_rate = (campaign.opened_count / campaign.sent_count * 100) if campaign.sent_count > 0 else 0
                click_rate = (campaign.clicked_count / campaign.delivered_count * 100) if campaign.delivered_count > 0 else 0
                conversion_rate = (campaign.conversion_count / campaign.sent_count * 100) if campaign.sent_count > 0 else 0
                
                return {
                    "campaign_id": campaign.id,
                    "campaign_name": campaign.name,
                    "type": campaign.type.value,
                    "status": campaign.status.value,
                    "sent_count": campaign.sent_count,
                    "delivered_count": campaign.delivered_count,
                    "opened_count": campaign.opened_count,
                    "clicked_count": campaign.clicked_count,
                    "conversion_count": campaign.conversion_count,
                    "revenue": float(campaign.revenue),
                    "open_rate": round(open_rate, 2),
                    "click_rate": round(click_rate, 2),
                    "conversion_rate": round(conversion_rate, 2),
                    "roi": float(campaign.revenue - campaign.budget) if campaign.budget > 0 else 0
                }
            else:
                # 所有营销活动汇总
                campaigns = self.db.query(Campaign).filter(
                    Campaign.status.in_([CampaignStatus.RUNNING, CampaignStatus.COMPLETED])
                ).all()
                
                total_sent = sum(c.sent_count for c in campaigns)
                total_delivered = sum(c.delivered_count for c in campaigns)
                total_opened = sum(c.opened_count for c in campaigns)
                total_clicked = sum(c.clicked_count for c in campaigns)
                total_conversions = sum(c.conversion_count for c in campaigns)
                total_revenue = sum(float(c.revenue) for c in campaigns)
                
                avg_open_rate = (total_opened / total_sent * 100) if total_sent > 0 else 0
                avg_click_rate = (total_clicked / total_delivered * 100) if total_delivered > 0 else 0
                avg_conversion_rate = (total_conversions / total_sent * 100) if total_sent > 0 else 0
                
                return {
                    "total_campaigns": len(campaigns),
                    "total_sent": total_sent,
                    "total_delivered": total_delivered,
                    "total_opened": total_opened,
                    "total_clicked": total_clicked,
                    "total_conversions": total_conversions,
                    "total_revenue": total_revenue,
                    "average_open_rate": round(avg_open_rate, 2),
                    "average_click_rate": round(avg_click_rate, 2),
                    "average_conversion_rate": round(avg_conversion_rate, 2)
                }
            
        except Exception as e:
            logger.error(f"获取营销活动分析数据失败: {str(e)}")
            return {}
    
    async def get_funnel_analytics(self) -> Dict:
        """获取漏斗分析数据"""
        logger.info("获取漏斗分析数据")
        
        try:
            funnel_data = {
                "stages": [
                    {
                        "name": "新线索",
                        "count": self.db.query(Lead).filter(Lead.status == LeadStatus.NEW).count()
                    },
                    {
                        "name": "已联系",
                        "count": self.db.query(Lead).filter(Lead.status == LeadStatus.CONTACTED).count()
                    },
                    {
                        "name": "已合格",
                        "count": self.db.query(Lead).filter(Lead.status == LeadStatus.QUALIFIED).count()
                    },
                    {
                        "name": "报价中",
                        "count": self.db.query(Lead).filter(Lead.status == LeadStatus.PROPOSAL).count()
                    },
                    {
                        "name": "谈判中",
                        "count": self.db.query(Lead).filter(Lead.status == LeadStatus.NEGOTIATION).count()
                    },
                    {
                        "name": "已成交",
                        "count": self.db.query(Lead).filter(Lead.status == LeadStatus.WON).count()
                    }
                ]
            }
            
            # 计算各阶段转化率
            for i in range(len(funnel_data["stages"]) - 1):
                current_count = funnel_data["stages"][i]["count"]
                next_count = funnel_data["stages"][i + 1]["count"]
                
                conversion_rate = (next_count / current_count * 100) if current_count > 0 else 0
                funnel_data["stages"][i]["conversion_rate"] = round(conversion_rate, 2)
            
            return funnel_data
            
        except Exception as e:
            logger.error(f"获取漏斗分析数据失败: {str(e)}")
            return {}
    
    async def get_dashboard_summary(self) -> Dict:
        """获取仪表盘汇总数据"""
        logger.info("获取仪表盘汇总数据")
        
        try:
            # 今日数据
            today = datetime.now().date()
            today_start = datetime.combine(today, datetime.min.time())
            today_end = datetime.combine(today, datetime.max.time())
            
            # 本周数据
            week_start = today_start - timedelta(days=today.weekday())
            week_end = today_end
            
            # 本月数据
            month_start = today_start.replace(day=1)
            month_end = today_end
            
            # 获取各项指标
            today_leads = self.db.query(Lead).filter(
                Lead.created_at.between(today_start, today_end)
            ).count()
            
            week_leads = self.db.query(Lead).filter(
                Lead.created_at.between(week_start, week_end)
            ).count()
            
            month_leads = self.db.query(Lead).filter(
                Lead.created_at.between(month_start, month_end)
            ).count()
            
            today_conversions = self.db.query(Lead).filter(
                Lead.converted_at.between(today_start, today_end),
                Lead.status == LeadStatus.WON
            ).count()
            
            total_customers = self.db.query(Customer).count()
            active_campaigns = self.db.query(Campaign).filter(
                Campaign.status == CampaignStatus.RUNNING
            ).count()
            
            pending_followups = self.db.query(FollowUp).filter(
                FollowUp.status == FollowUpStatus.PLANNED,
                FollowUp.scheduled_at <= datetime.now()
            ).count()
            
            return {
                "today": {
                    "new_leads": today_leads,
                    "conversions": today_conversions
                },
                "week": {
                    "new_leads": week_leads
                },
                "month": {
                    "new_leads": month_leads
                },
                "overview": {
                    "total_customers": total_customers,
                    "active_campaigns": active_campaigns,
                    "pending_followups": pending_followups
                }
            }
            
        except Exception as e:
            logger.error(f"获取仪表盘汇总数据失败: {str(e)}")
            return {}
    
    async def build_customer_profile(self, customer_id: int) -> Dict:
        """构建客户画像"""
        logger.info(f"构建客户画像: {customer_id}")
        
        try:
            customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
            
            if not customer:
                return {}
            
            # 获取客户的所有跟进记录
            followups = self.db.query(FollowUp).filter(
                FollowUp.customer_id == customer_id
            ).all()
            
            # 分析跟进记录
            followup_analysis = {
                "total_followups": len(followups),
                "completed_followups": len([f for f in followups if f.status == FollowUpStatus.COMPLETED]),
                "preferred_channel": self._analyze_preferred_channel(followups),
                "response_pattern": self._analyze_response_pattern(followups)
            }
            
            # 构建画像
            profile = {
                "customer_id": customer_id,
                "basic_info": {
                    "name": customer.name,
                    "company": customer.company,
                    "industry": customer.industry,
                    "company_size": customer.company_size,
                    "location": customer.location
                },
                "engagement": {
                    "lifetime_value": float(customer.lifetime_value),
                    "total_followups": followup_analysis["total_followups"],
                    "preferred_channel": followup_analysis["preferred_channel"]
                },
                "preferences": {
                    "contact_method": customer.preferred_contact_method,
                    "language": customer.preferred_language,
                    "timezone": customer.timezone
                },
                "behavior": {
                    "response_pattern": followup_analysis["response_pattern"],
                    "engagement_level": self._calculate_engagement_level(customer, followups)
                },
                "tags": customer.tags or [],
                "score": self._calculate_customer_score(customer, followups)
            }
            
            return profile
            
        except Exception as e:
            logger.error(f"构建客户画像失败: {str(e)}")
            return {}
    
    def _analyze_preferred_channel(self, followups: List[FollowUp]) -> str:
        """分析偏好的跟进渠道"""
        if not followups:
            return "email"
        
        channel_counts = {}
        for followup in followups:
            channel = followup.type.value
            channel_counts[channel] = channel_counts.get(channel, 0) + 1
        
        return max(channel_counts, key=channel_counts.get) if channel_counts else "email"
    
    def _analyze_response_pattern(self, followups: List[FollowUp]) -> str:
        """分析响应模式"""
        if not followups:
            return "unknown"
        
        completed = len([f for f in followups if f.status == FollowUpStatus.COMPLETED])
        no_response = len([f for f in followups if f.status == FollowUpStatus.NO_RESPONSE])
        
        if completed > no_response:
            return "responsive"
        elif no_response > completed:
            return "unresponsive"
        else:
            return "moderate"
    
    def _calculate_engagement_level(self, customer: Customer, followups: List[FollowUp]) -> str:
        """计算参与度等级"""
        if customer.lifetime_value and float(customer.lifetime_value) > 10000:
            return "high"
        elif len(followups) > 5:
            return "medium"
        else:
            return "low"
    
    def _calculate_customer_score(self, customer: Customer, followups: List[FollowUp]) -> int:
        """计算客户评分"""
        score = 0
        
        # 基于生命周期价值
        if customer.lifetime_value:
            ltv = float(customer.lifetime_value)
            if ltv > 50000:
                score += 40
            elif ltv > 20000:
                score += 30
            elif ltv > 10000:
                score += 20
            elif ltv > 5000:
                score += 10
        
        # 基于参与度
        if len(followups) > 10:
            score += 20
        elif len(followups) > 5:
            score += 10
        
        # 基于状态
        if customer.status == CustomerStatus.ACTIVE:
            score += 30
        
        return min(score, 100)