"""
线索收集器基类
"""
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
from sqlalchemy.orm import Session
from datetime import datetime
import asyncio
import aiohttp
from loguru import logger

from app.models.lead import Lead, LeadSource, LeadStatus
from app.config import settings


class LeadCollector(ABC):
    """线索收集器基类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    @abstractmethod
    async def collect(self, keywords: List[str], max_results: int = 100) -> List[Dict]:
        """收集线索"""
        pass
    
    @abstractmethod
    async def parse_data(self, raw_data: Dict) -> Dict:
        """解析原始数据"""
        pass
    
    def create_lead(self, lead_data: Dict) -> Optional[Lead]:
        """创建线索记录"""
        try:
            # 检查是否已存在（根据email或phone）
            existing_lead = None
            if lead_data.get("email"):
                existing_lead = self.db.query(Lead).filter(
                    Lead.email == lead_data["email"]
                ).first()
            elif lead_data.get("phone"):
                existing_lead = self.db.query(Lead).filter(
                    Lead.phone == lead_data["phone"]
                ).first()
            
            if existing_lead:
                logger.info(f"线索已存在: {lead_data.get('name')}")
                return existing_lead
            
            # 创建新线索
            lead = Lead(
                name=lead_data.get("name", ""),
                email=lead_data.get("email"),
                phone=lead_data.get("phone"),
                company=lead_data.get("company"),
                position=lead_data.get("position"),
                source=lead_data.get("source", LeadSource.OTHER),
                status=LeadStatus.NEW,
                score=lead_data.get("score", 0),
                industry=lead_data.get("industry"),
                location=lead_data.get("location"),
                website=lead_data.get("website"),
                requirements=lead_data.get("requirements"),
                tags=lead_data.get("tags", []),
                utm_source=lead_data.get("utm_source"),
                utm_medium=lead_data.get("utm_medium"),
                utm_campaign=lead_data.get("utm_campaign"),
                first_contact=datetime.now()
            )
            
            self.db.add(lead)
            self.db.commit()
            self.db.refresh(lead)
            
            logger.info(f"成功创建线索: {lead.name} (ID: {lead.id})")
            return lead
            
        except Exception as e:
            logger.error(f"创建线索失败: {str(e)}")
            self.db.rollback()
            return None
    
    async def batch_create_leads(self, leads_data: List[Dict]) -> List[Lead]:
        """批量创建线索"""
        leads = []
        for lead_data in leads_data:
            lead = self.create_lead(lead_data)
            if lead:
                leads.append(lead)
        return leads
    
    async def fetch_url(self, url: str, params: Dict = None) -> Optional[Dict]:
        """异步获取URL内容"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    headers=self.headers,
                    params=params,
                    timeout=30
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.warning(f"请求失败: {url}, 状态码: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"获取URL失败 {url}: {str(e)}")
            return None
    
    def calculate_lead_score(self, lead_data: Dict) -> int:
        """计算线索评分"""
        score = 0
        
        # 基础信息完整性
        if lead_data.get("email"):
            score += 20
        if lead_data.get("phone"):
            score += 20
        if lead_data.get("company"):
            score += 15
        if lead_data.get("position"):
            score += 10
        
        # 公司规模
        company_size = lead_data.get("company_size")
        if company_size:
            if company_size in ["大型企业", "500人以上"]:
                score += 20
            elif company_size in ["中型企业", "100-500人"]:
                score += 15
            elif company_size in ["小型企业", "10-100人"]:
                score += 10
        
        # 行业匹配度
        target_industries = ["科技", "互联网", "软件", "AI", "人工智能"]
        industry = lead_data.get("industry", "")
        if any(target in industry for target in target_industries):
            score += 15
        
        return min(score, 100)  # 最高100分