# 数据模型与ORM映射

<cite>
**本文档引用的文件**
- [database/models.py](file://database/models.py)
- [config.py](file://config.py)
- [api/app.py](file://api/app.py)
- [requirements.txt](file://requirements.txt)
- [basic_test.py](file://basic_test.py)
- [view_data.py](file://view_data.py)
- [sql_query.py](file://sql_query.py)
- [crawlers/base_crawler.py](file://crawlers/base_crawler.py)
- [analysis/text_analyzer.py](file://analysis/text_analyzer.py)
</cite>

## 目录
1. [项目概述](#项目概述)
2. [数据库架构概览](#数据库架构概览)
3. [核心数据模型](#核心数据模型)
4. [数据库表结构详解](#数据库表结构详解)
5. [ORM操作接口](#orm操作接口)
6. [数据验证与约束](#数据验证与约束)
7. [查询示例与最佳实践](#查询示例与最佳实践)
8. [性能优化策略](#性能优化策略)
9. [故障排除指南](#故障排除指南)
10. [总结](#总结)

## 项目概述

Comate Feedback System 是一个综合性的用户反馈管理系统，采用SQLite作为底层数据库，通过Python原生的sqlite3模块实现数据持久化。该系统专注于从多个社交平台（GitHub、Discord、论坛、Reddit、Twitter、Stack Overflow、知乎、微博）收集用户反馈，并提供完整的数据分析和解决方案生成能力。

### 技术栈特点
- **数据库层**: SQLite轻量级数据库，适合中小规模应用
- **ORM层**: 原生SQLAlchemy风格的封装，提供类型安全的数据库操作
- **数据类型**: 支持JSON序列化的复杂数据结构
- **事务管理**: 原生事务支持，确保数据一致性

## 数据库架构概览

系统采用三层数据库架构，清晰分离数据存储、业务逻辑和应用接口：

```mermaid
graph TB
subgraph "应用层"
API[RESTful API]
WebApp[Web Dashboard]
end
subgraph "业务逻辑层"
DBManager[DatabaseManager]
Analyzer[Text Analyzer]
Generator[Solution Generator]
end
subgraph "数据存储层"
SQLite[(SQLite Database)]
Feedback[Feedback 表]
Solutions[Solutions 表]
Stats[Statistics 表]
end
API --> DBManager
WebApp --> DBManager
DBManager --> SQLite
SQLite --> Feedback
SQLite --> Solutions
SQLite --> Stats
Analyzer --> DBManager
Generator --> DBManager
```

**图表来源**
- [database/models.py](file://database/models.py#L6-L164)
- [api/app.py](file://api/app.py#L14-L18)

## 核心数据模型

### DatabaseManager 类架构

DatabaseManager是整个系统的数据库操作核心，提供了完整的CRUD操作和高级查询功能：

```mermaid
classDiagram
class DatabaseManager {
+string db_path
+__init__(db_path)
+init_database() void
+insert_feedback(feedback_data) int
+get_feedback_by_status(status) Dict[]
+update_feedback_status(feedback_id, status) void
+get_connection() Connection
+get_statistics(days) Dict
}
class Feedback {
+int id
+string platform
+string source_url
+string title
+string content
+string author
+datetime created_at
+datetime collected_at
+float sentiment_score
+string category
+string severity
+int priority
+string status
+string tags
+dict raw_data
}
class Solution {
+int id
+int feedback_id
+string solution_text
+datetime created_at
+string status
+string assignee
}
class Statistics {
+int id
+date date
+string platform
+string category
+int count
+float avg_sentiment
}
DatabaseManager --> Feedback : "manages"
DatabaseManager --> Solution : "manages"
DatabaseManager --> Statistics : "generates"
Feedback --> Solution : "has many"
```

**图表来源**
- [database/models.py](file://database/models.py#L6-L164)

**章节来源**
- [database/models.py](file://database/models.py#L6-L164)

## 数据库表结构详解

### Feedback 表（反馈数据表）

Feedback表是系统的核心表，存储从各个平台收集的用户反馈数据：

| 字段名 | 数据类型 | 约束 | 默认值 | 描述 |
|--------|----------|------|--------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | - | 主键，自增整数 |
| platform | TEXT | NOT NULL | - | 平台名称（github、discord、forum等） |
| source_url | TEXT | - | - | 原始内容URL |
| title | TEXT | - | - | 反馈标题 |
| content | TEXT | NOT NULL | - | 反馈内容（必填） |
| author | TEXT | - | - | 作者信息 |
| created_at | DATETIME | - | - | 创建时间 |
| collected_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 当前时间戳 | 收集时间 |
| sentiment_score | REAL | - | - | 情感分数（-1到1） |
| category | TEXT | - | - | 问题分类 |
| severity | TEXT | - | - | 严重程度 |
| priority | INTEGER | - | - | 优先级数值 |
| status | TEXT | DEFAULT 'pending' | pending | 处理状态 |
| tags | TEXT | - | - | JSON格式标签数组 |
| raw_data | TEXT | - | - | JSON格式原始数据 |

#### 关键字段语义分析

**平台字段 (platform)**: 标识反馈来源平台，支持多种社交平台：
- `github`: GitHub Issues和Pull Requests
- `discord`: Discord服务器消息
- `forum`: 论坛帖子
- `reddit`: Reddit子版块帖子
- `twitter`: Twitter推文
- `stackoverflow`: Stack Overflow问题
- `zhihu`: 知乎回答
- `weibo`: 微博话题

**情感分数 (sentiment_score)**: 基于SnowNLP的情感分析结果，范围为-1到1：
- -1 到 -0.3: 负面情绪
- -0.3 到 0.3: 中性情绪  
- 0.3 到 1: 正面情绪

**优先级 (priority)**: 数值化优先级评估，用于排序和过滤：
- 90-100: 高优先级
- 70-89: 中高优先级
- 50-69: 中等优先级
- 30-49: 中低优先级
- 1-29: 低优先级

**状态字段 (status)**: 反馈处理生命周期：
- `pending`: 待处理
- `in_progress`: 处理中
- `resolved`: 已解决
- `closed`: 已关闭

### Solutions 表（解决方案表）

Solutions表与Feedback表建立一对多关系，存储针对每个反馈的解决方案：

| 字段名 | 数据类型 | 约束 | 默认值 | 描述 |
|--------|----------|------|--------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | - | 主键，自增整数 |
| feedback_id | INTEGER | FOREIGN KEY | - | 关联的反馈ID |
| solution_text | TEXT | NOT NULL | - | 解决方案内容（必填） |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 当前时间戳 | 创建时间 |
| status | TEXT | DEFAULT 'proposed' | proposed | 解决方案状态 |
| assignee | TEXT | - | - | 负责人 |

#### 外键关联关系

```mermaid
erDiagram
FEEDBACK {
int id PK
string platform
string source_url
string title
text content
string author
datetime created_at
datetime collected_at
float sentiment_score
string category
string severity
int priority
string status
text tags
text raw_data
}
SOLUTIONS {
int id PK
int feedback_id FK
text solution_text
datetime created_at
string status
string assignee
}
STATISTICS {
int id PK
date date
string platform
string category
int count
float avg_sentiment
}
FEEDBACK ||--o{ SOLUTIONS : "has solutions"
```

**图表来源**
- [database/models.py](file://database/models.py#L17-L60)

**章节来源**
- [database/models.py](file://database/models.py#L17-L60)

## ORM操作接口

### DatabaseManager 核心方法

DatabaseManager提供了丰富的ORM操作接口，支持完整的CRUD操作：

#### 数据插入接口

```mermaid
sequenceDiagram
participant Client as 客户端
participant Manager as DatabaseManager
participant SQLite as SQLite数据库
participant JSON as JSON处理
Client->>Manager : insert_feedback(feedback_data)
Manager->>JSON : json.dumps(tags)
Manager->>JSON : json.dumps(raw_data)
Manager->>SQLite : INSERT INTO feedback
SQLite-->>Manager : feedback_id
Manager-->>Client : 返回自增ID
```

**图表来源**
- [database/models.py](file://database/models.py#L65-L94)

#### 数据查询接口

**按状态查询反馈**:
- 方法: `get_feedback_by_status(status)`
- 参数: status (默认为'pending')
- 返回: 按优先级降序、创建时间降序排列的反馈列表
- 特点: 自动处理JSON字段的反序列化

**分页查询实现**:
- 支持动态条件构建
- 分离计数查询和数据查询
- 自动处理JSON字段转换

#### 数据更新接口

**状态更新**:
- 方法: `update_feedback_status(feedback_id, status)`
- 支持的状态: pending, in_progress, resolved, closed
- 自动事务管理

**章节来源**
- [database/models.py](file://database/models.py#L65-L127)

### API层集成

RESTful API通过DatabaseManager提供标准化的数据访问接口：

```mermaid
sequenceDiagram
participant Browser as 浏览器
participant API as Flask API
participant Manager as DatabaseManager
participant SQLite as SQLite
Browser->>API : GET /api/feedback?status=pending
API->>Manager : get_feedback_by_status('pending')
Manager->>SQLite : SELECT * FROM feedback WHERE status = ?
SQLite-->>Manager : 查询结果
Manager->>Manager : JSON反序列化
Manager-->>API : 格式化数据
API-->>Browser : JSON响应
```

**图表来源**
- [api/app.py](file://api/app.py#L24-L90)

**章节来源**
- [api/app.py](file://api/app.py#L24-L90)

## 数据验证与约束

### 字段约束体系

系统实现了多层次的数据验证机制：

#### 数据库层面约束

**必填字段验证**:
- `content`: 必须包含实际反馈内容
- `platform`: 必须指定有效的平台标识
- `sentiment_score`: 情感分数范围验证

**数据类型约束**:
- `priority`: 整数类型，通常范围在1-100
- `sentiment_score`: 浮点数，范围-1.0到1.0
- `created_at`: DATETIME类型，自动时间戳

#### 应用层面验证

**状态枚举验证**:
```python
VALID_STATUSES = ['pending', 'in_progress', 'resolved', 'closed']
```

**分类标签验证**:
```python
ISSUE_CATEGORIES = [
    '功能缺陷', '性能问题', '用户体验', '功能请求',
    '文档问题', '安装部署', '兼容性问题', '其他'
]
```

**严重程度验证**:
```python
SEVERITY_LEVELS = ['紧急', '高', '中', '低']
```

### 数据完整性保证

#### 外键约束
- Solutions表的`feedback_id`字段引用Feedback表的`id`字段
- 数据库自动维护参照完整性

#### 默认值策略
- `collected_at`: CURRENT_TIMESTAMP
- `status`: 'pending'
- `solutions.status`: 'proposed'

**章节来源**
- [config.py](file://config.py#L62-L79)
- [database/models.py](file://database/models.py#L117-L127)

## 查询示例与最佳实践

### 基础查询模式

#### 按平台筛选反馈
```python
# 查询特定平台的反馈
cursor.execute('''
    SELECT * FROM feedback 
    WHERE platform = ? 
    ORDER BY priority DESC
''', ('github',))
```

#### 按优先级排序
```python
# 高优先级反馈排序
cursor.execute('''
    SELECT * FROM feedback 
    WHERE status = 'pending'
    ORDER BY priority DESC, created_at DESC
''')
```

#### 统计各分类数量
```python
# 按分类统计数量
cursor.execute('''
    SELECT category, COUNT(*) as count
    FROM feedback 
    GROUP BY category
''')
```

### 高级查询模式

#### 时间范围查询
```python
# 近30天内的反馈统计
cursor.execute('''
    SELECT platform, COUNT(*) as count, AVG(sentiment_score) as avg_sentiment
    FROM feedback 
    WHERE created_at >= datetime('now', '-30 days')
    GROUP BY platform
''')
```

#### 复合条件查询
```python
# 多条件组合查询
conditions = ['status = ?']
params = [status]

if category:
    conditions.append('category = ?')
    params.append(category)

if severity:
    conditions.append('severity = ?')
    params.append(severity)

where_clause = ' AND '.join(conditions)
cursor.execute(f'''
    SELECT * FROM feedback WHERE {where_clause}
    ORDER BY priority DESC, created_at DESC
''', params)
```

### 性能优化查询

#### 索引策略
虽然当前使用的是SQLite的默认索引，但以下查询模式可以进一步优化：
- `platform`字段上的查询
- `created_at`字段的时间范围查询
- `status`字段的状态过滤

#### 分页查询优化
```python
# 分页查询模板
offset = (page - 1) * per_page
cursor.execute(f'''
    SELECT * FROM feedback WHERE {where_clause}
    ORDER BY priority DESC, created_at DESC
    LIMIT ? OFFSET ?
''', params + [per_page, offset])
```

**章节来源**
- [database/models.py](file://database/models.py#L96-L115)
- [api/app.py](file://api/app.py#L34-L64)

## 性能优化策略

### 数据库性能优化

#### 连接管理
- 使用连接池模式：`get_connection()`方法提供连接复用
- 及时关闭数据库连接，避免连接泄漏
- 批量操作时保持连接打开状态

#### 事务优化
- 单个操作使用自动提交
- 复杂操作组合使用显式事务
- 错误处理时自动回滚

#### 查询优化
- 使用参数化查询防止SQL注入
- 合理使用LIMIT和OFFSET进行分页
- 避免SELECT *，只查询需要的字段

### 内存优化策略

#### JSON数据处理
- 使用json模块进行序列化/反序列化
- 避免重复的JSON转换操作
- 对大型JSON对象进行流式处理

#### 数据缓存
- 在应用层缓存频繁查询的结果
- 使用LRU缓存策略管理热点数据
- 定期清理过期的缓存数据

### 扩展性考虑

#### 数据库迁移
- 当前使用SQLite，适合开发和小型部署
- 生产环境中可考虑迁移到PostgreSQL或MySQL
- 提供数据库抽象层，便于迁移

#### 分布式部署
- 支持多实例部署
- 数据库文件可通过网络共享
- 考虑使用分布式文件系统

**章节来源**
- [database/models.py](file://database/models.py#L129-L131)

## 故障排除指南

### 常见问题诊断

#### 数据库连接问题
**症状**: 连接超时或拒绝连接
**原因**: 数据库文件被锁定或权限不足
**解决方案**:
1. 检查数据库文件权限
2. 确认没有其他进程占用数据库
3. 使用适当的连接超时设置

#### 数据完整性问题
**症状**: 外键约束违反或数据不一致
**原因**: 并发写入或事务未正确提交
**解决方案**:
1. 实现适当的锁机制
2. 确保事务的原子性
3. 添加数据验证检查

#### 性能问题
**症状**: 查询响应缓慢
**原因**: 缺少索引或查询过于复杂
**解决方案**:
1. 分析查询执行计划
2. 添加适当的索引
3. 优化查询语句结构

### 调试工具和技术

#### 数据库状态检查
```python
# 基础连接测试
def test_database_connection():
    try:
        conn = sqlite3.connect('comate_feedback.db')
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        result = cursor.fetchone()
        conn.close()
        return result[0] == 1
    except Exception as e:
        return False
```

#### 数据完整性验证
```python
# JSON字段验证
def validate_json_fields(data):
    try:
        if 'tags' in data:
            json.loads(data['tags'] or '[]')
        if 'raw_data' in data:
            json.loads(data['raw_data'] or '{}')
        return True
    except json.JSONDecodeError:
        return False
```

### 监控和日志

#### 关键指标监控
- 数据库连接数
- 查询执行时间
- 错误率统计
- 数据增长趋势

#### 日志记录策略
- 记录所有数据库操作
- 记录性能瓶颈
- 记录错误和异常
- 保留足够的历史信息

**章节来源**
- [basic_test.py](file://basic_test.py#L11-L66)

## 总结

Comate Feedback System 的数据模型设计体现了简洁性和实用性的平衡。通过SQLite的原生支持和精心设计的DatabaseManager类，系统实现了：

### 设计优势
1. **简洁性**: 基于原生sqlite3的轻量级实现，减少外部依赖
2. **类型安全**: 通过Python类型注解提供编译时检查
3. **数据完整性**: 多层次的验证和约束机制
4. **可扩展性**: 清晰的架构设计支持功能扩展

### 技术特色
1. **JSON支持**: 原生支持复杂数据结构存储
2. **事务管理**: 原生事务支持确保数据一致性
3. **性能优化**: 合理的查询模式和连接管理
4. **错误处理**: 完善的异常处理和恢复机制

### 应用价值
该数据模型为用户反馈管理提供了坚实的基础，支持：
- 多平台数据收集和统一管理
- 智能化的问题分类和优先级评估
- 完整的解决方案跟踪和统计分析
- 可扩展的API接口和Web界面

通过持续的优化和扩展，该系统能够满足从小型团队到企业级应用的各种需求，为用户提供高质量的反馈管理体验。