# API参考

<cite>
**本文档中引用的文件**
- [api/app.py](file://api/app.py)
- [config.py](file://config.py)
- [database/models.py](file://database/models.py)
- [analysis/text_analyzer.py](file://analysis/text_analyzer.py)
- [analysis/solution_generator.py](file://analysis/solution_generator.py)
- [README.md](file://README.md)
- [QUICKSTART.md](file://QUICKSTART.md)
</cite>

## 目录
1. [简介](#简介)
2. [系统架构概览](#系统架构概览)
3. [API端点详解](#api端点详解)
4. [数据模型](#数据模型)
5. [认证与安全](#认证与安全)
6. [错误处理](#错误处理)
7. [使用示例](#使用示例)
8. [集成指南](#集成指南)
9. [性能优化](#性能优化)
10. [故障排除](#故障排除)

## 简介

Comate AI负向体验解决方案系统提供了一套完整的RESTful API，用于管理、分析和处理来自各个平台的用户负面反馈。该API系统基于Flask框架构建，支持实时数据抓取、智能分析、解决方案生成和可视化监控等功能。

### 主要特性
- **全面的反馈管理**：获取、查询、更新和管理用户反馈
- **智能分析引擎**：情感分析、问题分类、严重程度评估
- **解决方案生成**：基于AI的解决方案建议和行动计划
- **实时监控**：统计数据和趋势分析
- **多平台支持**：GitHub、Discord、论坛、Reddit、Twitter等

## 系统架构概览

```mermaid
graph TB
subgraph "客户端层"
WebApp[Web应用]
MobileApp[移动应用]
ThirdParty[第三方系统]
end
subgraph "API网关层"
Flask[Flask应用]
CORS[CORS中间件]
end
subgraph "业务逻辑层"
FeedbackMgr[反馈管理器]
Analyzer[文本分析器]
Solver[解决方案生成器]
StatsMgr[统计管理器]
end
subgraph "数据访问层"
DB[(SQLite数据库)]
Models[数据模型]
end
subgraph "外部服务"
GitHub[GitHub API]
Discord[Discord API]
Forums[论坛爬虫]
Social[社交媒体]
end
WebApp --> Flask
MobileApp --> Flask
ThirdParty --> Flask
Flask --> CORS
Flask --> FeedbackMgr
Flask --> Analyzer
Flask --> Solver
Flask --> StatsMgr
FeedbackMgr --> DB
Analyzer --> Models
Solver --> Models
StatsMgr --> DB
FeedbackMgr --> GitHub
FeedbackMgr --> Discord
FeedbackMgr --> Forums
FeedbackMgr --> Social
```

**图表来源**
- [api/app.py](file://api/app.py#L1-L345)
- [database/models.py](file://database/models.py#L1-L164)

## API端点详解

### 1. 获取反馈列表

**端点**: `GET /api/feedback`

**描述**: 获取符合条件的反馈列表，支持分页和过滤查询。

**请求参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| status | string | 否 | 反馈状态：pending（待处理）、in_progress（处理中）、resolved（已解决）、closed（已关闭） |
| category | string | 否 | 问题分类：功能缺陷、性能问题、用户体验、功能请求等 |
| severity | string | 否 | 严重程度：紧急、高、中、低 |
| page | integer | 否 | 页码，默认为1 |
| per_page | integer | 否 | 每页条数，默认为20 |

**响应格式**:
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "platform": "github",
      "source_url": "https://github.com/comate-ai/comate/issues/1",
      "title": "系统启动时崩溃",
      "content": "在Windows 10环境下启动应用时经常出现崩溃，错误代码0x0001",
      "author": "user1",
      "created_at": "2024-01-15T10:30:00",
      "sentiment_score": -0.8,
      "category": "功能缺陷",
      "severity": "紧急",
      "priority": 95,
      "status": "pending",
      "tags": ["崩溃", "Windows", "启动"],
      "raw_data": {
        "issue_number": 1,
        "labels": ["bug", "critical"]
      }
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "pages": 8
  }
}
```

**状态码**:
- `200 OK`: 成功获取反馈列表
- `500 Internal Server Error`: 服务器内部错误

**节来源**
- [api/app.py](file://api/app.py#L24-L90)

### 2. 获取反馈详情

**端点**: `GET /api/feedback/{feedback_id}`

**描述**: 获取指定ID的反馈详情，包括相关的解决方案历史。

**路径参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| feedback_id | integer | 是 | 反馈记录的唯一标识符 |

**响应格式**:
```json
{
  "success": true,
  "data": {
    "id": 1,
    "platform": "github",
    "source_url": "https://github.com/comate-ai/comate/issues/1",
    "title": "系统启动时崩溃",
    "content": "在Windows 10环境下启动应用时经常出现崩溃，错误代码0x0001",
    "author": "user1",
    "created_at": "2024-01-15T10:30:00",
    "sentiment_score": -0.8,
    "category": "功能缺陷",
    "severity": "紧急",
    "priority": 95,
    "status": "pending",
    "tags": ["崩溃", "Windows", "启动"],
    "raw_data": {
      "issue_number": 1,
      "labels": ["bug", "critical"]
    },
    "solutions": [
      {
        "id": 1,
        "feedback_id": 1,
        "solution_text": "立即启动紧急响应流程，核心开发团队优先处理",
        "created_at": "2024-01-15T11:00:00",
        "status": "proposed",
        "assignee": "开发团队"
      }
    ]
  }
}
```

**状态码**:
- `200 OK`: 成功获取反馈详情
- `404 Not Found`: 反馈不存在
- `500 Internal Server Error`: 服务器内部错误

**节来源**
- [api/app.py](file://api/app.py#L92-L134)

### 3. 更新反馈状态

**端点**: `PUT /api/feedback/{feedback_id}/status`

**描述**: 更新指定反馈的状态。

**路径参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| feedback_id | integer | 是 | 反馈记录的唯一标识符 |

**请求体**:
```json
{
  "status": "in_progress"
}
```

**请求参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| status | string | 是 | 新的状态值 |

**允许的状态值**:
- `pending`: 待处理
- `in_progress`: 处理中
- `resolved`: 已解决
- `closed`: 已关闭

**响应格式**:
```json
{
  "success": true,
  "message": "状态更新成功"
}
```

**状态码**:
- `200 OK`: 状态更新成功
- `400 Bad Request`: 无效的状态值
- `500 Internal Server Error`: 服务器内部错误

**节来源**
- [api/app.py](file://api/app.py#L135-L154)

### 4. 添加解决方案

**端点**: `POST /api/feedback/{feedback_id}/solution`

**描述**: 为指定反馈添加解决方案。

**路径参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| feedback_id | integer | 是 | 反馈记录的唯一标识符 |

**请求体**:
```json
{
  "solution_text": "解决方案描述",
  "assignee": "负责人"
}
```

**请求参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| solution_text | string | 是 | 解决方案的详细描述 |
| assignee | string | 否 | 负责人姓名或团队名称 |

**响应格式**:
```json
{
  "success": true,
  "data": {
    "id": 2
  },
  "message": "解决方案添加成功"
}
```

**状态码**:
- `200 OK`: 解决方案添加成功
- `400 Bad Request`: 解决方案内容不能为空
- `500 Internal Server Error`: 服务器内部错误

**节来源**
- [api/app.py](file://api/app.py#L156-L187)

### 5. 获取统计数据

**端点**: `GET /api/statistics`

**描述**: 获取系统统计数据，包括按平台、分类、状态和严重程度的统计信息。

**请求参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| days | integer | 否 | 统计的时间范围（天），默认30天 |

**响应格式**:
```json
{
  "success": true,
  "data": {
    "platform_stats": [
      ["github", 120, 0.15],
      ["forum", 80, -0.25],
      ["stackoverflow", 50, -0.1]
    ],
    "category_stats": [
      ["功能缺陷", 150],
      ["性能问题", 80],
      ["用户体验", 60],
      ["功能请求", 40]
    ],
    "daily_stats": [
      ["2024-01-15", 15],
      ["2024-01-16", 20],
      ["2024-01-17", 18]
    ],
    "status_stats": [
      ["pending", 100],
      ["in_progress", 50],
      ["resolved", 30],
      ["closed", 20]
    ],
    "severity_stats": [
      ["紧急", 25],
      ["高", 60],
      ["中", 45],
      ["低", 20]
    ]
  }
}
```

**状态码**:
- `200 OK`: 成功获取统计数据
- `500 Internal Server Error`: 服务器内部错误

**节来源**
- [api/app.py](file://api/app.py#L189-L246)

### 6. 文本分析

**端点**: `POST /api/analyze`

**描述**: 对输入的文本进行智能分析，包括情感分析、问题分类、严重程度评估等。

**请求体**:
```json
{
  "text": "使用过程中程序经常卡死，需要强制关闭重启，严重影响工作效率",
  "title": "程序经常卡死"
}
```

**请求参数**:

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| text | string | 是 | 要分析的文本内容 |
| title | string | 否 | 文本的标题（可选） |

**响应格式**:
```json
{
  "success": true,
  "data": {
    "analysis": {
      "sentiment_score": -0.75,
      "category": "性能问题",
      "severity": "高",
      "priority": 80,
      "tags": ["卡死", "性能", "重启"],
      "is_negative": true
    },
    "solutions": [
      "进行性能瓶颈分析和定位",
      "优化数据库查询和缓存策略",
      "考虑前端资源优化和懒加载",
      "制定性能优化roadmap",
      "建立性能基准测试"
    ]
  }
}
```

**状态码**:
- `200 OK`: 分析成功
- `400 Bad Request`: 文本内容不能为空
- `500 Internal Server Error`: 分析失败

**节来源**
- [api/app.py](file://api/app.py#L248-L283)

### 7. 获取仪表板数据

**端点**: `GET /api/dashboard`

**描述**: 获取仪表板的汇总数据，包括总体统计和最近活动。

**响应格式**:
```json
{
  "success": true,
  "data": {
    "summary": {
      "total_feedback": 300,
      "pending_count": 100,
      "urgent_count": 25,
      "avg_sentiment": -0.25
    },
    "recent_feedback": [
      {
        "title": "系统启动时崩溃",
        "category": "功能缺陷",
        "severity": "紧急",
        "created_at": "2024-01-15T10:30:00"
      },
      {
        "title": "界面响应速度慢",
        "category": "性能问题",
        "severity": "中",
        "created_at": "2024-01-14T15:20:00"
      }
    ]
  }
}
```

**状态码**:
- `200 OK`: 成功获取仪表板数据
- `500 Internal Server Error`: 服务器内部错误

**节来源**
- [api/app.py](file://api/app.py#L285-L342)

## 数据模型

### feedback表结构

| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | INTEGER | 主键，自增 |
| platform | TEXT | 来源平台（github、forum、discord等） |
| source_url | TEXT | 原始链接 |
| title | TEXT | 标题 |
| content | TEXT | 内容（必填） |
| author | TEXT | 作者 |
| created_at | DATETIME | 创建时间 |
| collected_at | DATETIME | 收集时间 |
| sentiment_score | REAL | 情感分数（-1到1） |
| category | TEXT | 问题分类 |
| severity | TEXT | 严重程度 |
| priority | INTEGER | 优先级（1-100） |
| status | TEXT | 处理状态 |
| tags | TEXT | 标签（JSON数组） |
| raw_data | TEXT | 原始数据（JSON对象） |

### solutions表结构

| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | INTEGER | 主键，自增 |
| feedback_id | INTEGER | 关联的反馈ID |
| solution_text | TEXT | 解决方案内容（必填） |
| created_at | DATETIME | 创建时间 |
| status | TEXT | 解决方案状态 |
| assignee | TEXT | 负责人 |

**节来源**
- [database/models.py](file://database/models.py#L16-L60)

## 认证与安全

### 当前认证机制

目前系统采用**无认证机制**，所有API端点均可直接访问。这种设计适用于开发和测试环境，但在生产环境中建议添加适当的认证机制。

### 推荐的安全措施

1. **API密钥认证**
   ```python
   # 示例：添加API密钥验证中间件
   @app.before_request
   def authenticate():
       api_key = request.headers.get('X-API-Key')
       if not api_key or not validate_api_key(api_key):
           return jsonify({'error': 'Invalid API key'}), 401
   ```

2. **速率限制**
   ```python
   from flask_limiter import Limiter
   from flask_limiter.util import get_remote_address
   
   limiter = Limiter(key_func=get_remote_address)
   
   @app.route('/api/feedback')
   @limiter.limit("100/minute")
   def get_feedback():
       pass
   ```

3. **HTTPS强制**
   - 使用SSL证书
   - 强制HTTPS重定向
   - 设置安全头

### 安全最佳实践

- **输入验证**: 对所有用户输入进行严格验证
- **输出编码**: 对敏感数据进行适当编码
- **日志记录**: 记录所有API访问和错误
- **错误处理**: 避免泄露敏感信息

## 错误处理

### 标准错误响应格式

```json
{
  "success": false,
  "error": "错误描述信息"
}
```

### 常见错误状态码

| 状态码 | 错误类型 | 描述 |
|--------|----------|------|
| 400 | Bad Request | 请求参数无效或缺失 |
| 404 | Not Found | 资源不存在 |
| 500 | Internal Server Error | 服务器内部错误 |
| 503 | Service Unavailable | 服务不可用 |

### 错误处理示例

```python
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': '资源未找到'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"服务器内部错误: {error}")
    return jsonify({
        'success': False,
        'error': '服务器内部错误，请稍后重试'
    }), 500
```

## 使用示例

### curl命令示例

#### 获取反馈列表
```bash
# 获取所有待处理反馈
curl -X GET "http://localhost:5000/api/feedback?status=pending&page=1&per_page=20"

# 获取特定分类的反馈
curl -X GET "http://localhost:5000/api/feedback?category=功能缺陷&severity=紧急"
```

#### 获取反馈详情
```bash
# 获取指定ID的反馈详情
curl -X GET "http://localhost:5000/api/feedback/1"
```

#### 更新反馈状态
```bash
# 更新反馈状态为处理中
curl -X PUT "http://localhost:5000/api/feedback/1/status" \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

#### 添加解决方案
```bash
# 为反馈添加解决方案
curl -X POST "http://localhost:5000/api/feedback/1/solution" \
  -H "Content-Type: application/json" \
  -d '{
    "solution_text": "已定位问题，正在修复中",
    "assignee": "张三"
  }'
```

#### 文本分析
```bash
# 分析文本内容
curl -X POST "http://localhost:5000/api/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "系统启动缓慢",
    "text": "应用启动时间过长，超过30秒才能进入主界面"
  }'
```

### Python客户端示例

```python
import requests
import json

class ComateFeedbackAPI:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_feedback_list(self, status=None, category=None, severity=None, page=1, per_page=20):
        """获取反馈列表"""
        params = {
            "page": page,
            "per_page": per_page
        }
        if status:
            params["status"] = status
        if category:
            params["category"] = category
        if severity:
            params["severity"] = severity
            
        response = self.session.get(f"{self.base_url}/api/feedback", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_feedback_detail(self, feedback_id):
        """获取反馈详情"""
        response = self.session.get(f"{self.base_url}/api/feedback/{feedback_id}")
        response.raise_for_status()
        return response.json()
    
    def update_feedback_status(self, feedback_id, status):
        """更新反馈状态"""
        data = {"status": status}
        response = self.session.put(f"{self.base_url}/api/feedback/{feedback_id}/status", 
                                  json=data)
        response.raise_for_status()
        return response.json()
    
    def add_solution(self, feedback_id, solution_text, assignee=""):
        """添加解决方案"""
        data = {
            "solution_text": solution_text,
            "assignee": assignee
        }
        response = self.session.post(f"{self.base_url}/api/feedback/{feedback_id}/solution", 
                                   json=data)
        response.raise_for_status()
        return response.json()
    
    def analyze_text(self, text, title=""):
        """分析文本"""
        data = {
            "text": text,
            "title": title
        }
        response = self.session.post(f"{self.base_url}/api/analyze", json=data)
        response.raise_for_status()
        return response.json()

# 使用示例
api = ComateFeedbackAPI()

# 获取待处理反馈
feedbacks = api.get_feedback_list(status="pending")

# 分析文本
analysis_result = api.analyze_text(
    "应用启动时经常卡死，需要强制关闭重启",
    "启动问题"
)

print(f"分析结果: {analysis_result['data']['analysis']}")
print(f"建议解决方案: {analysis_result['data']['solutions']}")
```

### JavaScript/Node.js客户端示例

```javascript
const axios = require('axios');

class ComateFeedbackClient {
    constructor(baseUrl = 'http://localhost:5000') {
        this.baseUrl = baseUrl;
        this.client = axios.create({
            baseURL: baseUrl,
            headers: {
                'Content-Type': 'application/json'
            }
        });
    }
    
    async getFeedbackList(params = {}) {
        try {
            const response = await this.client.get('/api/feedback', { params });
            return response.data;
        } catch (error) {
            console.error('获取反馈列表失败:', error);
            throw error;
        }
    }
    
    async getFeedbackDetail(feedbackId) {
        try {
            const response = await this.client.get(`/api/feedback/${feedbackId}`);
            return response.data;
        } catch (error) {
            console.error(`获取反馈 ${feedbackId} 详情失败:`, error);
            throw error;
        }
    }
    
    async updateFeedbackStatus(feedbackId, status) {
        try {
            const response = await this.client.put(
                `/api/feedback/${feedbackId}/status`,
                { status }
            );
            return response.data;
        } catch (error) {
            console.error(`更新反馈 ${feedbackId} 状态失败:`, error);
            throw error;
        }
    }
    
    async addSolution(feedbackId, solutionText, assignee = '') {
        try {
            const response = await this.client.post(
                `/api/feedback/${feedbackId}/solution`,
                { solution_text: solutionText, assignee }
            );
            return response.data;
        } catch (error) {
            console.error(`添加解决方案到反馈 ${feedbackId} 失败:`, error);
            throw error;
        }
    }
    
    async analyzeText(text, title = '') {
        try {
            const response = await this.client.post('/api/analyze', { text, title });
            return response.data;
        } catch (error) {
            console.error('文本分析失败:', error);
            throw error;
        }
    }
}

// 使用示例
(async () => {
    const client = new ComateFeedbackClient();
    
    try {
        // 获取待处理反馈
        const feedbacks = await client.getFeedbackList({ status: 'pending' });
        console.log('待处理反馈:', feedbacks);
        
        // 分析文本
        const analysis = await client.analyzeText(
            '应用启动时经常卡死，需要强制关闭重启',
            '启动问题'
        );
        console.log('分析结果:', analysis.data.analysis);
        console.log('解决方案建议:', analysis.data.solutions);
    } catch (error) {
        console.error('API调用失败:', error);
    }
})();
```

## 集成指南

### 第三方系统集成

#### 1. CI/CD流水线集成

```yaml
# GitHub Actions示例
name: 反馈处理自动化
on:
  issue:
    types: [opened, edited]

jobs:
  process-feedback:
    runs-on: ubuntu-latest
    steps:
      - name: 处理GitHub问题
        env:
          API_URL: ${{ secrets.API_URL }}
          API_KEY: ${{ secrets.API_KEY }}
        run: |
          # 获取问题详情
          ISSUE_DATA=$(curl -s "https://api.github.com/repos/${{ github.repository }}/issues/${{ github.event.issue.number }}")
          
          # 发送到Comate API
          curl -X POST "${API_URL}/api/analyze" \
            -H "Content-Type: application/json" \
            -H "X-API-Key: ${API_KEY}" \
            -d "{
              \"title\": \"$(echo $ISSUE_DATA | jq -r '.title')\",
              \"text\": \"$(echo $ISSUE_DATA | jq -r '.body')\"
            }"
```

#### 2. Slack通知集成

```python
import requests
import json

def send_slack_notification(channel, message):
    """发送Slack通知"""
    slack_webhook = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
    
    payload = {
        "channel": channel,
        "username": "Comate反馈机器人",
        "icon_emoji": ":robot_face:",
        "text": message
    }
    
    response = requests.post(slack_webhook, json=payload)
    return response.status_code == 200

# 集成到API回调
def notify_on_new_feedback(feedback):
    """当有新反馈时发送通知"""
    message = f"🔔 新反馈已创建!\n\n" \
              f"标题: {feedback['title']}\n" \
              f"分类: {feedback['category']}\n" \
              f"严重程度: {feedback['severity']}\n" \
              f"链接: {feedback['source_url']}"
    
    send_slack_notification("#feedback-alerts", message)
```

#### 3. 邮件通知集成

```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email_notification(to_email, subject, body):
    """发送邮件通知"""
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "your-email@gmail.com"
    sender_password = "your-app-password"
    
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject
    
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"发送邮件失败: {e}")
        return False

# 集成到API回调
def notify_on_critical_feedback(feedback):
    """当有紧急反馈时发送邮件通知"""
    if feedback['severity'] == '紧急':
        subject = f"紧急反馈提醒: {feedback['title']}"
        body = f"""
        尊敬的团队，

        您收到一条紧急反馈，请立即处理：

        标题: {feedback['title']}
        分类: {feedback['category']}
        严重程度: {feedback['severity']}
        内容: {feedback['content']}
        创建时间: {feedback['created_at']}
        链接: {feedback['source_url']}

        请尽快处理并更新状态。

        此致，
        Comate反馈系统
        """
        
        send_email_notification("team@example.com", subject, body)
```

### OpenAPI/Swagger规范

以下是API的OpenAPI规范示例：

```yaml
openapi: 3.0.0
info:
  title: Comate AI反馈管理系统API
  description: 管理和分析用户反馈的RESTful API
  version: 1.0.0
  
servers:
  - url: http://localhost:5000
    description: 本地开发环境
  
paths:
  /api/feedback:
    get:
      summary: 获取反馈列表
      parameters:
        - name: status
          in: query
          schema:
            type: string
          description: 反馈状态
        - name: category
          in: query
          schema:
            type: string
          description: 问题分类
        - name: severity
          in: query
          schema:
            type: string
          description: 严重程度
        - name: page
          in: query
          schema:
            type: integer
            default: 1
          description: 页码
        - name: per_page
          in: query
          schema:
            type: integer
            default: 20
          description: 每页条数
      responses:
        '200':
          description: 成功获取反馈列表
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/FeedbackListResponse'
        '500':
          description: 服务器内部错误

  /api/feedback/{feedback_id}:
    get:
      summary: 获取反馈详情
      parameters:
        - name: feedback_id
          in: path
          required: true
          schema:
            type: integer
          description: 反馈ID
      responses:
        '200':
          description: 成功获取反馈详情
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/FeedbackDetailResponse'
        '404':
          description: 反馈不存在
        '500':
          description: 服务器内部错误

components:
  schemas:
    FeedbackListResponse:
      type: object
      properties:
        success:
          type: boolean
        data:
          type: array
          items:
            $ref: '#/components/schemas/Feedback'
        pagination:
          $ref: '#/components/schemas/Pagination'
    
    FeedbackDetailResponse:
      type: object
      properties:
        success:
          type: boolean
        data:
          $ref: '#/components/schemas/FeedbackWithSolutions'
    
    Feedback:
      type: object
      properties:
        id:
          type: integer
        platform:
          type: string
        source_url:
          type: string
        title:
          type: string
        content:
          type: string
        author:
          type: string
        created_at:
          type: string
          format: date-time
        sentiment_score:
          type: number
        category:
          type: string
        severity:
          type: string
        priority:
          type: integer
        status:
          type: string
        tags:
          type: array
          items:
            type: string
        raw_data:
          type: object
    
    FeedbackWithSolutions:
      allOf:
        - $ref: '#/components/schemas/Feedback'
        - type: object
          properties:
            solutions:
              type: array
              items:
                $ref: '#/components/schemas/Solution'
    
    Solution:
      type: object
      properties:
        id:
          type: integer
        feedback_id:
          type: integer
        solution_text:
          type: string
        created_at:
          type: string
          format: date-time
        status:
          type: string
        assignee:
          type: string
    
    Pagination:
      type: object
      properties:
        page:
          type: integer
        per_page:
          type: integer
        total:
          type: integer
        pages:
          type: integer
```

## 性能优化

### 1. 数据库优化

#### 索引策略
```sql
-- 为常用查询字段创建索引
CREATE INDEX idx_feedback_status ON feedback(status);
CREATE INDEX idx_feedback_category ON feedback(category);
CREATE INDEX idx_feedback_severity ON feedback(severity);
CREATE INDEX idx_feedback_created_at ON feedback(created_at);

-- 为解决方案表创建索引
CREATE INDEX idx_solutions_feedback_id ON solutions(feedback_id);
```

#### 查询优化
```python
# 使用连接池
from sqlalchemy import create_engine
engine = create_engine('sqlite:///comate_feedback.db', pool_size=20, max_overflow=0)

# 使用预编译语句
cursor.execute('SELECT * FROM feedback WHERE id = ?', (feedback_id,))
```

### 2. 缓存策略

```python
from functools import lru_cache
from flask_caching import Cache

cache = Cache(config={'CACHE_TYPE': 'simple'})

@cache.memoize(timeout=300)  # 缓存5分钟
def get_cached_statistics(days=30):
    return db.get_statistics(days)

# 在API中使用缓存
@app.route('/api/statistics')
def get_statistics():
    days = int(request.args.get('days', 30))
    stats = get_cached_statistics(days)
    return jsonify(stats)
```

### 3. 异步处理

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor(max_workers=4)

async def async_analyze_text(text, title):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        executor, 
        lambda: text_analyzer.analyze_text(text, title)
    )
    return result

@app.route('/api/analyze', methods=['POST'])
async def analyze_text_async():
    data = request.get_json()
    text = data.get('text', '')
    title = data.get('title', '')
    
    if not text:
        return jsonify({'success': False, 'error': '文本内容不能为空'}), 400
    
    try:
        result = await async_analyze_text(text, title)
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        logger.error(f"文本分析失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
```

### 4. 批量操作

```python
@app.route('/api/batch/feedback', methods=['POST'])
def batch_update_feedback():
    """批量更新反馈状态"""
    data = request.get_json()
    updates = data.get('updates', [])
    
    results = []
    for update in updates:
        try:
            feedback_id = update.get('id')
            new_status = update.get('status')
            
            if new_status not in ['pending', 'in_progress', 'resolved', 'closed']:
                raise ValueError('无效的状态')
            
            db.update_feedback_status(feedback_id, new_status)
            results.append({
                'id': feedback_id,
                'success': True,
                'message': '状态更新成功'
            })
        except Exception as e:
            results.append({
                'id': update.get('id'),
                'success': False,
                'error': str(e)
            })
    
    return jsonify({
        'success': True,
        'results': results,
        'summary': {
            'total': len(updates),
            'success': sum(1 for r in results if r['success']),
            'failed': sum(1 for r in results if not r['success'])
        }
    })
```

## 故障排除

### 常见问题及解决方案

#### 1. API响应缓慢

**症状**: API请求响应时间超过5秒

**可能原因**:
- 数据库查询性能问题
- 缺少适当的索引
- 查询过于复杂

**解决方案**:
```python
# 添加查询日志
import time
from functools import wraps

def log_query_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        query_time = time.time() - start_time
        
        if query_time > 1.0:  # 超过1秒记录日志
            logger.warning(f"查询耗时 {query_time:.2f} 秒: {func.__name__}")
        
        return result
    return wrapper

# 应用到数据库查询
@log_query_time
def get_feedback_by_status(self, status='pending'):
    # 查询逻辑
    pass
```

#### 2. 内存使用过高

**症状**: 系统内存使用率持续上升

**可能原因**:
- 大量数据同时加载到内存
- 缺少数据分页处理
- 缓存策略不当

**解决方案**:
```python
# 实现流式处理
def stream_feedback_results(query, batch_size=100):
    offset = 0
    while True:
        batch = query.limit(batch_size).offset(offset).all()
        if not batch:
            break
        
        for item in batch:
            yield item
        
        offset += batch_size

# 在API中使用流式处理
@app.route('/api/export/feedback')
def export_feedback():
    query = db.session.query(Feedback)
    
    def generate():
        yield '{"feedback": [\n'
        first = True
        for feedback in stream_feedback_results(query):
            if not first:
                yield ',\n'
            first = False
            yield json.dumps(feedback.to_dict())
        yield '\n]}'
    
    return Response(generate(), mimetype='application/json')
```

#### 3. 数据库锁定

**症状**: 出现"database is locked"错误

**可能原因**:
- 多个并发写入操作
- 长时间持有数据库连接
- 缺少适当的事务管理

**解决方案**:
```python
# 使用连接池和超时设置
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'sqlite:///comate_feedback.db',
    poolclass=QueuePool,
    pool_size=10,
    pool_timeout=30,
    pool_recycle=3600
)

# 实现重试机制
import time
from functools import wraps

def retry_on_db_lock(max_retries=3, delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except OperationalError as e:
                    if 'database is locked' in str(e) and attempt < max_retries - 1:
                        time.sleep(delay * (attempt + 1))
                        continue
                    raise
            return None
        return wrapper
    return decorator

# 应用到数据库操作
@retry_on_db_lock()
def update_feedback_status(self, feedback_id, status):
    # 更新逻辑
    pass
```

#### 4. 文本分析性能问题

**症状**: 文本分析API响应缓慢

**可能原因**:
- NLP模型计算复杂度高
- 缺少模型缓存
- 输入文本过大

**解决方案**:
```python
# 实现文本分析缓存
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_analyze_text(text_hash, title_hash):
    """缓存文本分析结果"""
    text = cache.get(f"text:{text_hash}")
    title = cache.get(f"title:{title_hash}")
    
    if not text or not title:
        # 从缓存重建
        text = cache.get(f"text:{text_hash}")
        title = cache.get(f"title:{title_hash}")
    
    return text_analyzer.analyze_text(text, title)

@app.route('/api/analyze', methods=['POST'])
def analyze_text_optimized():
    data = request.get_json()
    text = data.get('text', '')
    title = data.get('title', '')
    
    # 生成哈希值用于缓存
    import hashlib
    text_hash = hashlib.md5(text.encode()).hexdigest()
    title_hash = hashlib.md5(title.encode()).hexdigest()
    
    try:
        # 尝试从缓存获取
        cached_result = cached_analyze_text(text_hash, title_hash)
        
        if cached_result:
            return jsonify({
                'success': True,
                'data': cached_result,
                'cached': True
            })
        
        # 如果缓存未命中，执行分析
        result = text_analyzer.analyze_text(text, title)
        
        # 缓存结果
        cache.set(f"text:{text_hash}", text, timeout=3600)
        cache.set(f"title:{title_hash}", title, timeout=3600)
        
        return jsonify({
            'success': True,
            'data': result,
            'cached': False
        })
        
    except Exception as e:
        logger.error(f"文本分析失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
```

### 监控和日志

#### 1. API性能监控

```python
from prometheus_client import Counter, Histogram, generate_latest
import time

# 指标定义
request_count = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
request_duration = Histogram('api_request_duration_seconds', 'API request duration', ['method', 'endpoint'])

def monitor_api(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        method = request.method
        endpoint = request.endpoint or request.path
        
        # 记录开始时间
        start_time = time.time()
        
        try:
            response = func(*args, **kwargs)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            raise
        finally:
            # 记录指标
            duration = time.time() - start_time
            request_count.labels(method=method, endpoint=endpoint, status=str(status_code)).inc()
            request_duration.labels(method=method, endpoint=endpoint).observe(duration)
        
        return response
    return wrapper

# Prometheus端点
@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype='text/plain')
```

#### 2. 错误追踪

```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

# 配置Sentry
sentry_sdk.init(
    dsn="https://example@sentry.io/123456",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)

# 全局错误处理
@app.errorhandler(Exception)
def handle_exception(e):
    # 上报到Sentry
    sentry_sdk.capture_exception(e)
    
    logger.error(f"未处理的异常: {str(e)}", exc_info=True)
    
    return jsonify({
        'success': False,
        'error': '服务器内部错误，请联系技术支持'
    }), 500
```

### 调试建议

#### 1. 启用详细日志

```python
import logging
from logging.handlers import RotatingFileHandler

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]',
    handlers=[
        RotatingFileHandler('logs/api.log', maxBytes=10*1024*1024, backupCount=10),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# 在API中添加调试信息
@app.route('/api/debug')
def debug_endpoint():
    logger.debug("调试端点被访问")
    
    # 记录请求信息
    logger.debug(f"请求方法: {request.method}")
    logger.debug(f"请求头: {dict(request.headers)}")
    logger.debug(f"请求参数: {request.args}")
    logger.debug(f"请求体: {request.get_json()}")
    
    # 记录数据库状态
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(feedback)")
        tables = cursor.fetchall()
        logger.debug(f"数据库表结构: {tables}")
        conn.close()
    except Exception as e:
        logger.error(f"获取数据库信息失败: {e}")
    
    return jsonify({
        'success': True,
        'message': '调试信息已记录'
    })
```

#### 2. 性能分析工具

```python
import cProfile
import pstats
from io import StringIO

def profile_api(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        
        try:
            result = func(*args, **kwargs)
        finally:
            pr.disable()
            
            # 输出性能分析结果
            s = StringIO()
            ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
            ps.print_stats()
            
            logger.info(f"API性能分析:\n{s.getvalue()}")
        
        return result
    return wrapper

# 应用到特定API
@app.route('/api/performance-test')
@profile_api
def performance_test():
    # 性能测试逻辑
    time.sleep(0.1)  # 模拟处理时间
    return jsonify({'success': True})
```

通过这些详细的API参考文档，开发者可以全面了解系统的RESTful API功能，包括所有可用的端点、参数、响应格式和使用示例。文档还提供了实际的代码示例和集成指南，帮助外部系统轻松集成该API。