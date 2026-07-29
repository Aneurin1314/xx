# AI自动获客系统

一个基于AI技术的企业级自动获客系统，支持多渠道线索收集、智能客户跟进、AI内容生成和数据分析。

## 📋 系统特性

### 核心功能

1. **多渠道线索收集**
   - 社交媒体平台（微博、抖音、LinkedIn）
   - 搜索引擎优化（Google、百度）
   - 邮件营销（订阅者、咨询者）
   - 微信生态（公众号、小程序、微信群）
   - 官网/落地页表单

2. **智能客户跟进**
   - 自动化跟进任务调度
   - AI智能推荐跟进方式
   - 个性化跟进内容生成
   - 跟进效果追踪与分析

3. **AI营销内容生成**
   - 邮件营销内容自动生成
   - 微信消息个性化生成
   - 社交媒体文案创作
   - 落地页文案优化
   - 广告文案A/B测试

4. **数据分析与画像**
   - 实时数据仪表盘
   - 线索转化漏斗分析
   - 客户画像构建
   - 营销活动效果分析
   - ROI追踪

### 技术特点

- **后端**: Python 3.9+ / FastAPI
- **数据库**: PostgreSQL / Redis
- **AI集成**: OpenAI GPT-4 / LangChain
- **任务调度**: Celery / APScheduler
- **前端**: HTML5 / CSS3 / JavaScript

## 🚀 快速开始

### 环境要求

- Python 3.9 或更高版本
- PostgreSQL 12+
- Redis 6+
- Node.js 14+ (可选，用于前端构建)

### 安装步骤

1. **克隆项目**
```bash
cd /workspace/ai-customer-acquisition
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件，填入您的配置信息
```

4. **初始化数据库**
```bash
# 创建数据库
createdb ai_acquisition

# 运行迁移（如果有）
python -c "from app.database import init_db; init_db()"
```

5. **启动服务**
```bash
# 启动后端API服务
python -m app.main

# 或使用uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

6. **访问前端**
```bash
# 在浏览器中打开
# file:///workspace/ai-customer-acquisition/frontend/index.html
# 或使用简单的HTTP服务器
cd frontend
python -m http.server 8080
```

### 访问地址

- **API文档**: http://localhost:8000/docs
- **前端界面**: http://localhost:8080
- **健康检查**: http://localhost:8000/health

## 📁 项目结构

```
ai-customer-acquisition/
├── app/
│   ├── api/                  # API路由
│   │   ├── leads.py          # 线索管理API
│   │   ├── customers.py      # 客户管理API
│   │   ├── campaigns.py      # 营销活动API
│   │   ├── followups.py      # 跟进记录API
│   │   ├── analytics.py      # 数据分析API
│   │   └── content.py        # 内容生成API
│   ├── models/               # 数据模型
│   │   ├── user.py           # 用户模型
│   │   ├── lead.py           # 线索模型
│   │   ├── customer.py       # 客户模型
│   │   ├── followup.py       # 跟进记录模型
│   │   ├── campaign.py       # 营销活动模型
│   │   ├── content.py        # 内容模型
│   │   └── analytics.py      # 分析数据模型
│   ├── services/             # 业务逻辑服务
│   │   ├── lead_collector.py          # 线索收集基类
│   │   ├── social_media_collector.py  # 社交媒体收集器
│   │   ├── seo_collector.py           # SEO收集器
│   │   ├── email_collector.py         # 邮件收集器
│   │   ├── wechat_collector.py        # 微信收集器
│   │   ├── followup_service.py        # 跟进服务
│   │   ├── ai_content_generator.py    # AI内容生成服务
│   │   └── analytics_service.py       # 数据分析服务
│   ├── config.py             # 配置文件
│   ├── database.py           # 数据库连接
│   └── main.py               # 主应用
├── frontend/
│   └── index.html            # 前端界面
├── requirements.txt          # Python依赖
├── .env.example              # 环境变量示例
└── README.md                 # 项目文档
```

## 🔧 配置说明

### 必需配置项

在 `.env` 文件中配置以下必需项：

```env
# 数据库
DATABASE_URL=postgresql://user:password@localhost:5432/ai_acquisition
REDIS_URL=redis://localhost:6379/0

# AI服务
OPENAI_API_KEY=your-openai-api-key

# 应用密钥
SECRET_KEY=your-secret-key
```

### 可选配置项

```env
# 邮件服务
SENDGRID_API_KEY=your-sendgrid-api-key

# 微信集成
WECHAT_APP_ID=your-wechat-app-id
WECHAT_APP_SECRET=your-wechat-app-secret

# 社交媒体
WEIBO_API_KEY=your-weibo-api-key
DOUYIN_API_KEY=your-douyin-api-key

# SEO
GOOGLE_SEARCH_API_KEY=your-google-api-key
BAIDU_API_KEY=your-baidu-api-key
```

## 📊 API使用示例

### 1. 自动收集线索

```bash
curl -X POST "http://localhost:8000/api/v1/leads/collect" \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": ["AI解决方案", "数字化转型"],
    "sources": ["social_media", "seo", "wechat"],
    "max_results": 50
  }'
```

### 2. 创建跟进任务

```bash
curl -X POST "http://localhost:8000/api/v1/followups/" \
  -H "Content-Type: application/json" \
  -d '{
    "lead_id": 1,
    "type": "email",
    "subject": "产品介绍",
    "content": "您好..."
  }'
```

### 3. 执行自动跟进

```bash
curl -X POST "http://localhost:8000/api/v1/followups/auto"
```

### 4. 生成营销内容

```bash
curl -X POST "http://localhost:8000/api/v1/content/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "content_type": "email",
    "recipient_name": "张总",
    "company": "ABC科技",
    "purpose": "介绍AI解决方案"
  }'
```

### 5. 获取数据分析

```bash
# 获取仪表盘数据
curl "http://localhost:8000/api/v1/analytics/dashboard"

# 获取线索分析
curl "http://localhost:8000/api/v1/analytics/leads?start_date=2024-01-01&end_date=2024-12-31"

# 获取客户画像
curl "http://localhost:8000/api/v1/analytics/customers/1/profile"
```

## 🔐 安全建议

1. **生产环境配置**
   - 修改 `SECRET_KEY` 为强密码
   - 启用 HTTPS
   - 配置防火墙规则
   - 定期备份数据库

2. **API密钥管理**
   - 不要在代码中硬编码密钥
   - 使用环境变量或密钥管理服务
   - 定期轮换密钥

3. **数据安全**
   - 加密敏感数据
   - 实施访问控制
   - 记录操作日志

## 📈 性能优化

1. **数据库优化**
   - 添加适当的索引
   - 配置连接池
   - 使用查询缓存

2. **缓存策略**
   - Redis缓存热点数据
   - API响应缓存
   - 静态资源CDN

3. **异步处理**
   - 使用Celery处理耗时任务
   - 异步API调用
   - 批量数据处理

## 🐛 故障排查

### 常见问题

1. **数据库连接失败**
```bash
# 检查PostgreSQL服务状态
sudo systemctl status postgresql

# 检查数据库连接
psql -h localhost -U postgres -d ai_acquisition
```

2. **Redis连接失败**
```bash
# 检查Redis服务状态
sudo systemctl status redis

# 测试连接
redis-cli ping
```

3. **API启动失败**
```bash
# 检查端口占用
lsof -i :8000

# 查看日志
tail -f logs/app.log
```

## 📝 开发计划

### Phase 1 (已完成)
- ✅ 核心数据模型设计
- ✅ 多渠道线索收集
- ✅ 智能跟进系统
- ✅ AI内容生成
- ✅ 数据分析模块
- ✅ 基础API接口
- ✅ 前端管理界面

### Phase 2 (计划中)
- 🔄 用户认证与权限管理
- 🔄 实时数据推送
- 🔄 高级数据可视化
- 🔄 移动端适配
- 🔄 第三方集成（CRM、ERP）

### Phase 3 (未来)
- 📅 机器学习模型优化
- 📅 多租户支持
- 📅 国际化
- 📅 企业级部署方案

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 许可证

本项目仅供学习和演示使用。

## 📧 联系方式

如有问题或建议，请通过以下方式联系：
- 项目地址：`/workspace/ai-customer-acquisition`
- API文档：http://localhost:8000/docs

---

**祝您使用愉快！** 🎉