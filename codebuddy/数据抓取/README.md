# Comate AI产品负向体验解决方案系统

## 项目概述

这是一个专为Comate AI产品设计的负向体验解决方案系统，能够自动抓取、分析和处理来自各个平台的用户负面反馈，帮助产品团队快速识别问题并制定解决方案。

## 系统功能

### 🔍 数据抓取模块
- **GitHub Issues抓取**：自动监控GitHub仓库中的bug报告和问题反馈
- **论坛爬虫**：抓取官方论坛、社区论坛中的负面帖子
- **Discord监控**：实时监控Discord社区中的用户抱怨
- **Reddit爬虫**：抓取Reddit社区中的相关讨论和问题
- **Twitter爬虫**：监控Twitter上的产品提及和用户反馈
- **StackOverflow爬虫**：抓取技术问答平台上的问题和讨论
- **知乎爬虫**：监控知乎平台上的相关问题和文章
- **微博爬虫**：抓取微博上的产品讨论和用户反馈
- **可扩展架构**：支持快速添加新的数据源平台

### 📊 智能分析模块
- **情感分析**：使用NLP技术识别文本情感倾向和负面程度
- **专业分类系统**：
  * **功能类**：新功能需求、功能改进、功能缺陷
  * **性能类**：响应慢、内存占用、CPU占用、网络问题
  * **界面类**：UI设计、交互体验、可访问性
  * **兼容性类**：浏览器兼容、设备兼容、系统兼容
  * **安全类**：数据泄露、权限问题、恶意攻击
- **多维度优先级算法**：
  * **影响范围**（40%权重）：评估用户影响面和平台传播力
  * **业务重要性**（30%权重）：基于问题类型和严重程度
  * **技术复杂度**（20%权重）：评估解决难度和资源需求
  * **紧急程度**（10%权重）：时间敏感性和处理优先级

### 💡 解决方案生成
- **智能建议**：基于问题类型和严重程度生成解决方案建议
- **行动计划**：制定详细的处理计划和时间表
- **责任分配**：建议合适的处理团队和负责人
- **成功指标**：定义问题解决的衡量标准

### 📈 可视化面板
- **实时监控**：显示反馈数量、处理状态等关键指标
- **趋势分析**：展示问题趋势和分类统计
- **处理进度**：跟踪问题解决进度和状态
- **响应式设计**：支持桌面和移动设备访问

## 技术架构

### 后端技术栈
- **Python 3.8+**：主要开发语言
- **Flask**：Web框架和API服务
- **SQLite**：轻量级数据库存储
- **BeautifulSoup4**：网页解析
- **Requests**：HTTP请求处理
- **Jieba**：中文分词
- **SnowNLP**：中文情感分析
- **Scikit-learn**：机器学习算法

### 前端技术栈
- **HTML5/CSS3**：页面结构和样式
- **JavaScript (ES6+)**：交互逻辑
- **Chart.js**：数据可视化
- **Axios**：HTTP客户端

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd comate-feedback-system

# 安装Python依赖
pip install -r requirements.txt
```

### 2. 配置环境

```bash
# 复制环境配置文件
cp .env.example .env

# 编辑配置文件，填入必要的API密钥
vim .env
```

### 3. 配置说明

在`.env`文件中配置以下参数：

```env
# GitHub API Token（必需）
GITHUB_TOKEN=your_github_token_here

# Discord Token（可选）
DISCORD_TOKEN=your_discord_token_here

# 爬虫间隔时间（秒）
CRAWL_INTERVAL=3600

# 每次抓取的最大页数
MAX_PAGES=10
```

### 4. 启动系统

```bash
# 完整启动（Web服务器 + 数据管道）
python start.py

# 仅启动Web服务器
python start.py --web-only

# 仅启动数据处理管道
python start.py --pipeline-only

# 测试模式（执行一次数据抓取）
python start.py --test
```

### 5. 访问系统

启动成功后，访问 http://localhost:5000 查看管理面板。

## 系统配置

### GitHub配置

1. 在GitHub上创建Personal Access Token
2. 在`config.py`中配置要监控的仓库：

```python
PLATFORMS = {
    'github': {
        'repos': ['comate-ai/comate', 'comate-ai/comate-community'],
        'enabled': True
    }
}
```

### 论坛配置

在`config.py`中配置要监控的论坛URL：

```python
'forum': {
    'urls': [
        'https://forum.comate.ai',
        'https://community.comate.ai'
    ],
    'enabled': True
}
```

## API接口

### 获取反馈列表
```
GET /api/feedback?status=pending&category=功能缺陷&page=1
```

### 获取反馈详情
```
GET /api/feedback/{feedback_id}
```

### 更新反馈状态
```
PUT /api/feedback/{feedback_id}/status
Content-Type: application/json

{
    "status": "in_progress"
}
```

### 添加解决方案
```
POST /api/feedback/{feedback_id}/solution
Content-Type: application/json

{
    "solution_text": "解决方案描述",
    "assignee": "负责人"
}
```

### 获取统计数据
```
GET /api/statistics?days=30
```

### 文本分析
```
POST /api/analyze
Content-Type: application/json

{
    "text": "要分析的文本内容",
    "title": "标题（可选）"
}
```

## 数据库结构

### feedback表
- `id`: 主键
- `platform`: 来源平台
- `source_url`: 原始链接
- `title`: 标题
- `content`: 内容
- `author`: 作者
- `created_at`: 创建时间
- `sentiment_score`: 情感分数
- `category`: 问题分类
- `severity`: 严重程度
- `priority`: 优先级
- `status`: 处理状态
- `tags`: 标签

### solutions表
- `id`: 主键
- `feedback_id`: 关联反馈ID
- `solution_text`: 解决方案内容
- `assignee`: 负责人
- `status`: 解决方案状态

## 扩展开发

### 添加新的爬虫

1. 继承`BaseCrawler`类
2. 实现`crawl()`方法
3. 在`main_pipeline.py`中注册新爬虫

```python
from crawlers.base_crawler import BaseCrawler

class NewPlatformCrawler(BaseCrawler):
    def crawl(self):
        # 实现具体的抓取逻辑
        return feedback_list
```

### 自定义分析算法

修改`analysis/text_analyzer.py`中的分析方法：

```python
def custom_analyze(self, text: str) -> Dict:
    # 实现自定义分析逻辑
    return analysis_result
```

## 部署说明

### Docker部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "start.py"]
```

### 生产环境配置

1. 使用PostgreSQL或MySQL替代SQLite
2. 配置Redis用于缓存
3. 使用Nginx作为反向代理
4. 设置日志轮转和监控

## 监控和维护

### 日志管理

系统日志存储在`logs/`目录下：
- `feedback_pipeline.log`: 数据处理管道日志
- `web_server.log`: Web服务器日志

### 性能监控

- 监控数据库查询性能
- 跟踪API响应时间
- 观察内存和CPU使用情况

### 数据备份

定期备份数据库和配置文件：

```bash
# 备份数据库
cp comate_feedback.db backup/comate_feedback_$(date +%Y%m%d).db

# 备份配置
cp .env backup/env_$(date +%Y%m%d).backup
```

## 故障排除

### 常见问题

1. **GitHub API限制**
   - 检查Token是否有效
   - 注意API调用频率限制

2. **爬虫被阻止**
   - 调整请求间隔
   - 更换User-Agent
   - 使用代理服务器

3. **数据库锁定**
   - 检查并发访问
   - 优化数据库查询

4. **内存使用过高**
   - 调整批处理大小
   - 优化文本分析算法

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交代码变更
4. 创建Pull Request

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 邮箱: support@comate.ai
- GitHub Issues: 在项目仓库中提交Issue

---

**注意**: 本系统仅用于合法的产品反馈收集和分析，请遵守各平台的使用条款和隐私政策。