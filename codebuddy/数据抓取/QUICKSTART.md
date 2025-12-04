# 快速启动指南

## 🚀 5分钟快速体验

### 1. 环境准备
```bash
# 确保已安装Python 3.8+
python --version

# 克隆或下载项目到本地
# 进入项目目录
cd 数据抓取
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 基础配置
```bash
# 复制环境配置文件
cp .env.example .env

# 编辑配置文件（可选，系统可以在没有API密钥的情况下运行基本功能）
# vim .env
```

### 4. 测试系统
```bash
# 运行系统测试
python test_system.py
```

### 5. 启动系统
```bash
# 测试模式（执行一次数据处理）
python start.py --test

# 启动Web界面
python start.py --web-only
```

### 6. 访问系统
打开浏览器访问：http://localhost:5000

## 📋 功能演示

### 手动添加测试数据
```bash
# 进入Python交互环境
python

# 执行以下代码添加测试数据
from database.models import DatabaseManager
from datetime import datetime
import json

db = DatabaseManager()

# 添加测试反馈数据
test_feedbacks = [
    {
        'platform': 'github',
        'source_url': 'https://github.com/comate-ai/comate/issues/1',
        'title': '系统启动时崩溃',
        'content': '在Windows 10环境下启动应用时经常出现崩溃，错误代码0x0001',
        'author': 'user1',
        'created_at': datetime.now().isoformat(),
        'sentiment_score': -0.8,
        'category': '功能缺陷',
        'severity': '紧急',
        'priority': 95,
        'tags': ['崩溃', 'Windows', '启动'],
        'raw_data': {'issue_number': 1, 'labels': ['bug', 'critical']}
    },
    {
        'platform': 'forum',
        'source_url': 'https://forum.comate.ai/topic/123',
        'title': '界面响应速度慢',
        'content': '使用过程中发现界面响应很慢，特别是在处理大文件时',
        'author': 'user2',
        'created_at': datetime.now().isoformat(),
        'sentiment_score': -0.5,
        'category': '性能问题',
        'severity': '中',
        'priority': 70,
        'tags': ['性能', '响应慢', '大文件'],
        'raw_data': {'forum_id': 123, 'replies': 5}
    },
    {
        'platform': 'github',
        'source_url': 'https://github.com/comate-ai/comate/issues/2',
        'title': '希望添加自动保存功能',
        'content': '建议添加自动保存功能，避免意外关闭时丢失工作内容',
        'author': 'user3',
        'created_at': datetime.now().isoformat(),
        'sentiment_score': 0.2,
        'category': '功能请求',
        'severity': '低',
        'priority': 40,
        'tags': ['功能请求', '自动保存'],
        'raw_data': {'issue_number': 2, 'labels': ['enhancement']}
    }
]

for feedback in test_feedbacks:
    db.insert_feedback(feedback)

print("测试数据添加完成！")
```

### 测试文本分析功能
```bash
# 在浏览器中访问 http://localhost:5000
# 或者使用API测试

curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "title": "程序经常卡死",
    "text": "使用过程中程序经常卡死，需要强制关闭重启，严重影响工作效率"
  }'
```

## 🔧 配置说明

### 平台API配置

#### GitHub集成（推荐）
1. 访问 https://github.com/settings/tokens
2. 创建新的Personal Access Token
3. 选择权限：`repo` (如果是私有仓库) 或 `public_repo`
4. 在`.env`文件中设置：
```env
GITHUB_TOKEN=your_token_here
```

#### Reddit集成（可选）
1. 访问 https://www.reddit.com/prefs/apps
2. 创建新的应用程序，选择"script"类型
3. 获取client_id和client_secret
4. 在`.env`文件中设置：
```env
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
```

#### Twitter集成（可选）
1. 访问 https://developer.twitter.com/
2. 申请开发者账号并创建应用
3. 获取Bearer Token
4. 在`.env`文件中设置：
```env
TWITTER_BEARER_TOKEN=your_bearer_token
```

#### Discord集成（可选）
1. 访问 https://discord.com/developers/applications
2. 创建新的应用程序并添加Bot
3. 获取Bot Token
4. 在`.env`文件中设置：
```env
DISCORD_TOKEN=your_bot_token
```

#### StackOverflow集成（可选）
1. 访问 https://stackapps.com/apps/oauth/register
2. 注册应用获取API Key（提高请求限制）
3. 在`.env`文件中设置：
```env
STACKOVERFLOW_API_KEY=your_api_key
```

### 自定义监控目标
编辑 `config.py` 文件：
```python
PLATFORMS = {
    'github': {
        'repos': ['your-org/your-repo'],  # 修改为你的仓库
        'enabled': True
    },
    'forum': {
        'urls': ['https://your-forum.com'],  # 修改为你的论坛
        'enabled': True
    }
}
```

## 🐳 Docker部署

### 使用Docker Compose（推荐）
```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 手动Docker部署
```bash
# 构建镜像
docker build -t comate-feedback .

# 运行容器
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  --name comate-feedback \
  comate-feedback
```

## 📊 使用场景

### 1. 产品团队日常监控
- 每天查看新增负面反馈
- 按优先级处理问题
- 跟踪解决进度

### 2. 开发团队问题处理
- 查看技术类问题详情
- 获取解决方案建议
- 更新处理状态

### 3. 管理层决策支持
- 查看问题趋势分析
- 了解用户满意度变化
- 评估产品质量指标

## 🔍 故障排除

### 常见问题

**1. 依赖安装失败**
```bash
# 升级pip
pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

**2. 数据库权限问题**
```bash
# 确保数据目录有写权限
chmod 755 data/
```

**3. 端口被占用**
```bash
# 查看端口占用
lsof -i :5000

# 或者修改端口
export FLASK_RUN_PORT=5001
```

**4. GitHub API限制**
- 检查Token是否有效
- 注意API调用频率限制（每小时5000次）
- 考虑使用多个Token轮换

### 获取帮助
- 查看详细日志：`tail -f logs/feedback_pipeline.log`
- 运行系统测试：`python test_system.py`
- 检查配置文件：确保`.env`文件配置正确

## 📈 下一步

1. **配置真实数据源**：设置GitHub Token和论坛URL
2. **自定义分析规则**：根据产品特点调整分类和优先级算法
3. **集成通知系统**：添加邮件或Slack通知
4. **扩展数据源**：添加更多平台的爬虫
5. **优化部署**：使用生产级数据库和缓存

---

🎉 **恭喜！你已经成功搭建了Comate负向体验解决方案系统！**

如有问题，请查看完整文档 `README.md` 或提交Issue。