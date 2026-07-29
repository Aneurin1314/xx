"""
社交媒体线索收集器
"""
from typing import List, Dict, Optional
from datetime import datetime
import json
import re
from loguru import logger

from app.services.lead_collector import LeadCollector
from app.models.lead import LeadSource


class SocialMediaCollector(LeadCollector):
    """社交媒体线索收集器"""
    
    def __init__(self, db, platform: str = "weibo"):
        super().__init__(db)
        self.platform = platform.lower()
        
    async def collect(self, keywords: List[str], max_results: int = 100) -> List[Dict]:
        """从社交媒体平台收集线索"""
        leads_data = []
        
        try:
            if self.platform == "weibo":
                leads_data = await self._collect_from_weibo(keywords, max_results)
            elif self.platform == "douyin":
                leads_data = await self._collect_from_douyin(keywords, max_results)
            elif self.platform == "linkedin":
                leads_data = await self._collect_from_linkedin(keywords, max_results)
            else:
                logger.warning(f"不支持的社交媒体平台: {self.platform}")
                
        except Exception as e:
            logger.error(f"从{self.platform}收集线索失败: {str(e)}")
            
        return leads_data
    
    async def parse_data(self, raw_data: Dict) -> Dict:
        """解析社交媒体原始数据"""
        if self.platform == "weibo":
            return self._parse_weibo_data(raw_data)
        elif self.platform == "douyin":
            return self._parse_douyin_data(raw_data)
        elif self.platform == "linkedin":
            return self._parse_linkedin_data(raw_data)
        return {}
    
    async def _collect_from_weibo(self, keywords: List[str], max_results: int) -> List[Dict]:
        """从微博收集线索"""
        logger.info(f"开始从微博收集线索，关键词: {keywords}")
        
        leads_data = []
        
        # 模拟数据 - 实际应用中需要调用微博API或爬虫
        for keyword in keywords[:max_results]:
            # 这里应该是实际的API调用
            # 现在使用模拟数据演示
            mock_lead = {
                "name": f"微博用户_{keyword}",
                "source": LeadSource.WEIBO,
                "company": "示例公司",
                "position": "产品经理",
                "industry": "互联网",
                "location": "北京",
                "requirements": f"对{keyword}感兴趣",
                "tags": ["微博", "活跃用户"],
                "score": self.calculate_lead_score({
                    "company": "示例公司",
                    "position": "产品经理",
                    "industry": "互联网"
                }),
                "social_profiles": {
                    "weibo": f"https://weibo.com/u/mock_{keyword}"
                }
            }
            leads_data.append(mock_lead)
            
        return leads_data
    
    async def _collect_from_douyin(self, keywords: List[str], max_results: int) -> List[Dict]:
        """从抖音收集线索"""
        logger.info(f"开始从抖音收集线索，关键词: {keywords}")
        
        leads_data = []
        
        for keyword in keywords[:max_results]:
            mock_lead = {
                "name": f"抖音用户_{keyword}",
                "source": LeadSource.DOUYIN,
                "company": "科技公司",
                "position": "运营总监",
                "industry": "短视频",
                "location": "上海",
                "requirements": f"关注{keyword}相关内容",
                "tags": ["抖音", "创作者"],
                "score": self.calculate_lead_score({
                    "company": "科技公司",
                    "position": "运营总监",
                    "industry": "短视频"
                }),
                "social_profiles": {
                    "douyin": f"https://www.douyin.com/user/mock_{keyword}"
                }
            }
            leads_data.append(mock_lead)
            
        return leads_data
    
    async def _collect_from_linkedin(self, keywords: List[str], max_results: int) -> List[Dict]:
        """从LinkedIn收集线索"""
        logger.info(f"开始从LinkedIn收集线索，关键词: {keywords}")
        
        leads_data = []
        
        for keyword in keywords[:max_results]:
            mock_lead = {
                "name": f"LinkedIn用户_{keyword}",
                "source": LeadSource.SOCIAL_MEDIA,
                "company": "跨国企业",
                "position": "技术总监",
                "industry": "科技",
                "location": "深圳",
                "requirements": f"对{keyword}有专业需求",
                "tags": ["LinkedIn", "专业人士"],
                "score": self.calculate_lead_score({
                    "company": "跨国企业",
                    "position": "技术总监",
                    "industry": "科技"
                }),
                "social_profiles": {
                    "linkedin": f"https://www.linkedin.com/in/mock_{keyword}"
                }
            }
            leads_data.append(mock_lead)
            
        return leads_data
    
    def _parse_weibo_data(self, raw_data: Dict) -> Dict:
        """解析微博数据"""
        return {
            "name": raw_data.get("name", ""),
            "source": LeadSource.WEIBO,
            "company": raw_data.get("company"),
            "position": raw_data.get("position"),
            "location": raw_data.get("location"),
            "tags": raw_data.get("tags", []),
            "social_profiles": {
                "weibo": raw_data.get("profile_url")
            }
        }
    
    def _parse_douyin_data(self, raw_data: Dict) -> Dict:
        """解析抖音数据"""
        return {
            "name": raw_data.get("name", ""),
            "source": LeadSource.DOUYIN,
            "company": raw_data.get("company"),
            "position": raw_data.get("position"),
            "location": raw_data.get("location"),
            "tags": raw_data.get("tags", []),
            "social_profiles": {
                "douyin": raw_data.get("profile_url")
            }
        }
    
    def _parse_linkedin_data(self, raw_data: Dict) -> Dict:
        """解析LinkedIn数据"""
        return {
            "name": raw_data.get("name", ""),
            "source": LeadSource.SOCIAL_MEDIA,
            "company": raw_data.get("company"),
            "position": raw_data.get("position"),
            "location": raw_data.get("location"),
            "industry": raw_data.get("industry"),
            "tags": raw_data.get("tags", []),
            "social_profiles": {
                "linkedin": raw_data.get("profile_url")
            }
        }