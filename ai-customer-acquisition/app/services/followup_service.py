"""
智能客户跟进服务
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from loguru import logger

from app.models.lead import Lead, LeadStatus
from app.models.followup import FollowUp, FollowUpType, FollowUpStatus
from app.models.customer import Customer
from app.config import settings


class FollowUpService:
    """智能客户跟进服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create_followup(
        self,
        lead_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        followup_type: FollowUpType = FollowUpType.EMAIL,
        subject: str = "",
        content: str = "",
        scheduled_at: Optional[datetime] = None
    ) -> Optional[FollowUp]:
        """创建跟进记录"""
        try:
            followup = FollowUp(
                lead_id=lead_id,
                customer_id=customer_id,
                type=followup_type,
                status=FollowUpStatus.PLANNED,
                subject=subject,
                content=content,
                scheduled_at=scheduled_at or datetime.now()
            )
            
            self.db.add(followup)
            self.db.commit()
            self.db.refresh(followup)
            
            logger.info(f"成功创建跟进记录 ID: {followup.id}")
            return followup
            
        except Exception as e:
            logger.error(f"创建跟进记录失败: {str(e)}")
            self.db.rollback()
            return None
    
    async def complete_followup(
        self,
        followup_id: int,
        result: str,
        next_steps: Optional[str] = None
    ) -> bool:
        """完成跟进记录"""
        try:
            followup = self.db.query(FollowUp).filter(FollowUp.id == followup_id).first()
            
            if not followup:
                logger.warning(f"跟进记录不存在: {followup_id}")
                return False
            
            followup.status = FollowUpStatus.COMPLETED
            followup.result = result
            followup.completed_at = datetime.now()
            
            if next_steps:
                followup.ai_next_steps = next_steps
            
            self.db.commit()
            
            logger.info(f"跟进记录已完成: {followup_id}")
            return True
            
        except Exception as e:
            logger.error(f"完成跟进记录失败: {str(e)}")
            self.db.rollback()
            return False
    
    async def schedule_next_followup(
        self,
        lead_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        interval_hours: int = 24
    ) -> Optional[FollowUp]:
        """安排下次跟进"""
        try:
            # 获取线索或客户信息
            lead = None
            customer = None
            
            if lead_id:
                lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            if customer_id:
                customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
            
            if not lead and not customer:
                logger.warning("线索或客户不存在")
                return None
            
            # 根据AI分析建议跟进方式
            followup_type = await self._suggest_followup_type(lead, customer)
            scheduled_at = datetime.now() + timedelta(hours=interval_hours)
            
            # AI生成跟进内容
            ai_content = await self._generate_ai_followup_content(lead, customer)
            
            followup = FollowUp(
                lead_id=lead_id,
                customer_id=customer_id,
                type=followup_type,
                status=FollowUpStatus.PLANNED,
                subject=ai_content.get("subject", "跟进"),
                content=ai_content.get("content", ""),
                scheduled_at=scheduled_at,
                ai_suggested=1
            )
            
            self.db.add(followup)
            self.db.commit()
            self.db.refresh(followup)
            
            logger.info(f"已安排下次跟进 ID: {followup.id}, 时间: {scheduled_at}")
            return followup
            
        except Exception as e:
            logger.error(f"安排跟进失败: {str(e)}")
            self.db.rollback()
            return None
    
    async def auto_followup_leads(self) -> List[FollowUp]:
        """自动跟进线索"""
        logger.info("开始自动跟进线索")
        
        try:
            # 查询需要跟进的线索
            cutoff_time = datetime.now() - timedelta(hours=settings.FOLLOWUP_INTERVAL_HOURS)
            
            leads_to_followup = self.db.query(Lead).filter(
                Lead.status.in_([LeadStatus.NEW, LeadStatus.CONTACTED, LeadStatus.QUALIFIED]),
                (Lead.last_contact == None) | (Lead.last_contact < cutoff_time)
            ).limit(settings.MAX_DAILY_LEADS).all()
            
            created_followups = []
            
            for lead in leads_to_followup:
                # 检查跟进次数
                if lead.follow_up_count >= settings.MAX_FOLLOWUP_ATTEMPTS:
                    logger.info(f"线索 {lead.id} 已达到最大跟进次数")
                    continue
                
                # 安排自动跟进
                followup = await self.schedule_next_followup(lead_id=lead.id)
                
                if followup:
                    created_followups.append(followup)
                    
                    # 更新线索跟进信息
                    lead.next_follow_up = followup.scheduled_at
                    lead.follow_up_count += 1
                    self.db.commit()
            
            logger.info(f"自动跟进完成，共创建 {len(created_followups)} 个跟进任务")
            return created_followups
            
        except Exception as e:
            logger.error(f"自动跟进失败: {str(e)}")
            return []
    
    async def get_pending_followups(self, user_id: Optional[int] = None) -> List[FollowUp]:
        """获取待处理的跟进任务"""
        try:
            query = self.db.query(FollowUp).filter(
                FollowUp.status == FollowUpStatus.PLANNED,
                FollowUp.scheduled_at <= datetime.now()
            )
            
            if user_id:
                query = query.filter(FollowUp.user_id == user_id)
            
            followups = query.order_by(FollowUp.scheduled_at).all()
            return followups
            
        except Exception as e:
            logger.error(f"获取待处理跟进任务失败: {str(e)}")
            return []
    
    async def _suggest_followup_type(
        self,
        lead: Optional[Lead] = None,
        customer: Optional[Customer] = None
    ) -> FollowUpType:
        """AI建议跟进方式"""
        # 根据历史数据和偏好建议最佳跟进方式
        if customer and customer.preferred_contact_method:
            method_map = {
                "email": FollowUpType.EMAIL,
                "phone": FollowUpType.PHONE,
                "wechat": FollowUpType.WECHAT
            }
            return method_map.get(customer.preferred_contact_method, FollowUpType.EMAIL)
        
        # 默认根据线索评分选择
        if lead:
            if lead.score >= 80:
                return FollowUpType.PHONE  # 高质量线索用电话
            elif lead.score >= 50:
                return FollowUpType.EMAIL  # 中等质量用邮件
            else:
                return FollowUpType.WECHAT  # 低质量用微信
        
        return FollowUpType.EMAIL
    
    async def _generate_ai_followup_content(
        self,
        lead: Optional[Lead] = None,
        customer: Optional[Customer] = None
    ) -> Dict[str, str]:
        """AI生成跟进内容"""
        # 这里应该调用AI服务生成个性化内容
        # 现在返回模板内容
        
        name = lead.name if lead else (customer.name if customer else "客户")
        
        return {
            "subject": f"关于您的需求跟进 - {name}",
            "content": f"""
您好 {name}，

感谢您对我们AI解决方案的关注。

我想跟进一下之前沟通的内容，了解您目前的需求是否有变化。

我们最近推出了新的AI获客系统，具有以下特点：
- 多渠道自动获客
- AI智能内容生成
- 智能客户跟进
- 数据分析与画像

期待与您的进一步沟通。

此致
销售团队
            """.strip()
        }
    
    async def update_lead_status_after_followup(
        self,
        lead_id: int,
        followup_result: str
    ) -> bool:
        """根据跟进结果更新线索状态"""
        try:
            lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            
            if not lead:
                return False
            
            # 根据跟进结果更新状态
            if "有意向" in followup_result or "感兴趣" in followup_result:
                lead.status = LeadStatus.QUALIFIED
            elif "已购买" in followup_result or "成交" in followup_result:
                lead.status = LeadStatus.WON
                lead.converted_at = datetime.now()
            elif "拒绝" in followup_result or "不考虑" in followup_result:
                lead.status = LeadStatus.LOST
            elif "需要时间" in followup_result or "考虑中" in followup_result:
                lead.status = LeadStatus.NEGOTIATION
            else:
                lead.status = LeadStatus.CONTACTED
            
            lead.last_contact = datetime.now()
            self.db.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"更新线索状态失败: {str(e)}")
            self.db.rollback()
            return False