# GitHub爬虫实现

<cite>
**本文档引用的文件**
- [github_crawler.py](file://crawlers/github_crawler.py)
- [main_pipeline.py](file://main_pipeline.py)
- [config.py](file://config.py)
- [base_crawler.py](file://crawlers/base_crawler.py)
- [text_analyzer.py](file://analysis/text_analyzer.py)
- [requirements.txt](file://requirements.txt)
- [.env.example](file://.env.example)
- [test_crawlers.py](file://test_crawlers.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目架构概览](#项目架构概览)
3. [GitHubCrawler类核心实现](#githubcrawler类核心实现)
4. [认证机制与API配置](#认证机制与api配置)
5. [API请求频率限制处理](#api请求频率限制处理)
6. [负面内容识别逻辑](#负面内容识别逻辑)
7. [分页处理与增量抓取](#分页处理与增量抓取)
8. [数据交互模式](#数据交互模式)
9. [常见问题排查](#常见问题排查)
10. [总结](#总结)

## 简介

GitHub爬虫是Comate负向反馈管理系统的核心组件之一，专门负责从GitHub仓库的Issues中抓取用户反馈数据。该爬虫采用面向对象的设计模式，继承自基础爬虫类，实现了对GitHub REST API的封装和优化，具备智能的内容过滤、情感分析和优先级评估功能。

## 项目架构概览

系统采用模块化架构设计，各个爬虫模块独立运行并通过统一的管道进行协调：

```mermaid
graph TB
subgraph "主控制器"
MP[FeedbackPipeline]
MP --> GC[GitHubCrawler]
MP --> FC[ForumCrawler]
MP --> DC[DiscordCrawler]
MP --> RC[RedditCrawler]
MP --> TC[TwitterCrawler]
MP --> SOCS[StackOverflowCrawler]
MP --> ZHC[ZhihuCrawler]
MP --> WBC[WeiboCrawler]
end
subgraph "分析引擎"
TA[TextAnalyzer]
SG[SolutionGenerator]
end
subgraph "数据层"
DB[(Database)]
end
subgraph "外部API"
GH[GitHub API]
SO[StackOverflow API]
REDDIT[Reddit API]
TWITTER[Twitter API]
end
GC --> GH
SOCS --> SO
RC --> REDDIT
TC --> TWITTER
MP --> TA
MP --> SG
MP --> DB
TA --> GC
SG --> DB
```

**图表来源**
- [main_pipeline.py](file://main_pipeline.py#L22-L67)
- [github_crawler.py](file://crawlers/github_crawler.py#L7-L18)

**章节来源**
- [main_pipeline.py](file://main_pipeline.py#L22-L67)
- [config.py](file://config.py#L19-L55)

## GitHubCrawler类核心实现

### 类结构设计

GitHubCrawler类继承自BaseCrawler基类，实现了专门针对GitHub Issues的抓取逻辑：

```mermaid
classDiagram
class BaseCrawler {
+Dict config
+Session session
+__init__(config)
+crawl() Dict[]
+get_page(url, kwargs) Response
+random_delay(min_delay, max_delay)
+is_negative_content(text) bool
+clean_text(text) str
}
class GitHubCrawler {
+str token
+__init__(config)
+crawl() Dict[]
+crawl_repo_issues(repo) Dict[]
+process_issue(issue, repo) Dict
+is_negative_issue(issue) bool
+get_issue_comments(repo, issue_number) Dict[]
}
GitHubCrawler --|> BaseCrawler : 继承
```

**图表来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L7-L18)
- [base_crawler.py](file://crawlers/base_crawler.py#L9-L72)

### 初始化流程

GitHubCrawler的初始化过程包含认证令牌配置和HTTP会话设置：

```mermaid
sequenceDiagram
participant Config as 配置系统
participant GC as GitHubCrawler
participant Session as HTTP会话
participant API as GitHub API
Config->>GC : 传递配置字典
GC->>GC : 提取GITHUB_TOKEN
alt 令牌存在
GC->>Session : 设置认证头
Session->>Session : 更新User-Agent
Session->>API : 发送认证请求
else 令牌不存在
GC->>GC : 使用匿名访问
end
```

**图表来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L10-L17)
- [base_crawler.py](file://crawlers/base_crawler.py#L12-L17)

**章节来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L10-L17)

## 认证机制与API配置

### GITHUB_TOKEN配置方式

系统通过环境变量方式管理API认证令牌，支持灵活的配置管理：

| 配置项 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| GITHUB_TOKEN | String | '' | GitHub个人访问令牌 |
| DATABASE_URL | String | 'sqlite:///comate_feedback.db' | 数据库连接字符串 |
| MAX_PAGES | Integer | 10 | 单次抓取最大页数 |
| CRAWL_INTERVAL | Integer | 3600 | 抓取间隔（秒） |

### 权限要求

GitHub API访问需要以下权限级别：

- **公共仓库**: 无需特殊权限
- **私有仓库**: 需要`repo`权限范围
- **组织仓库**: 需要相应组织的访问权限

### 认证头设置

系统自动配置标准的GitHub API认证头：

```mermaid
flowchart TD
Start([初始化爬虫]) --> CheckToken{检查TOKEN是否存在}
CheckToken --> |存在| SetHeaders[设置认证头]
CheckToken --> |不存在| AnonymousAccess[匿名访问]
SetHeaders --> UpdateHeaders[更新User-Agent和Accept]
UpdateHeaders --> Ready[准备就绪]
AnonymousAccess --> Ready
```

**图表来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L12-L17)

**章节来源**
- [config.py](file://config.py#L11-L12)
- [.env.example](file://.env.example#L5-L6)

## API请求频率限制处理

### 速率限制机制

GitHub API实施严格的速率限制策略：

| 请求类型 | 匿名用户 | 认证用户 | 每小时限制 |
|----------|----------|----------|------------|
| 标准API | 60次 | 5000次 | 1小时 |
| GraphQL API | 5000次 | 50000次 | 1小时 |
| 搜索API | 10次 | 30次 | 1小时 |

### 应对策略

系统采用多层次的频率控制策略：

```mermaid
flowchart TD
APICall[API调用] --> RateLimit{检查配额}
RateLimit --> |充足| MakeRequest[发送请求]
RateLimit --> |接近限制| Delay[延迟执行]
RateLimit --> |超出限制| Wait[等待重置]
MakeRequest --> Success{请求成功?}
Success --> |是| ProcessResponse[处理响应]
Success --> |否| HandleError[处理错误]
Delay --> RandomDelay[随机延迟1-3秒]
Wait --> WaitForReset[等待配额重置]
ProcessResponse --> NextPage[下一页]
HandleError --> Retry[重试机制]
RandomDelay --> APICall
WaitForReset --> APICall
Retry --> APICall
```

**图表来源**
- [base_crawler.py](file://crawlers/base_crawler.py#L38-L41)
- [github_crawler.py](file://crawlers/github_crawler.py#L27-L27)

### 延迟机制实现

系统内置随机延迟机制防止被识别为爬虫：

**章节来源**
- [base_crawler.py](file://crawlers/base_crawler.py#L38-L41)
- [github_crawler.py](file://crawlers/github_crawler.py#L27-L27)

## 负面内容识别逻辑

### 错误关键词匹配

系统采用双层关键词匹配机制：

```mermaid
flowchart TD
Issue[Issue数据] --> ExtractText[提取标题和内容]
ExtractText --> CheckLabels{检查标签}
CheckLabels --> |匹配负面标签| Negative[标记为负面]
CheckLabels --> |不匹配| CheckKeywords{检查关键词}
CheckKeywords --> |匹配中文关键词| Negative
CheckKeywords --> |匹配英文关键词| Negative
CheckKeywords --> |都不匹配| Positive[标记为正面]
Negative --> Return[返回结果]
Positive --> Return
```

**图表来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L97-L116)

### 上下文分析

负面内容识别不仅依赖关键词匹配，还结合语义分析：

| 识别维度 | 关键词类别 | 权重系数 |
|----------|------------|----------|
| 标签匹配 | bug, error, issue, problem, crash, fail | 1.0 |
| 标题关键词 | bug, error, problem, crash, fail, broken | 0.8 |
| 内容关键词 | 不能, 无法, 崩溃, 卡顿, 慢 | 0.8 |
| 中文关键词 | 问题, 错误, 失败, 不能, 无法, 崩溃, 卡顿 | 0.9 |

### 情感分析集成

系统集成了情感分析模块，提供更精确的负面内容识别：

**章节来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L97-L116)
- [text_analyzer.py](file://analysis/text_analyzer.py#L190-L211)

## 分页处理与增量抓取

### 分页机制

GitHub API采用标准的分页查询模式：

```mermaid
sequenceDiagram
participant Crawler as GitHubCrawler
participant API as GitHub API
participant Parser as 数据解析器
loop 分页循环
Crawler->>API : GET /repos/{repo}/issues?page={page}&per_page=100
API->>Crawler : 返回当前页数据
Crawler->>Parser : 解析Issue列表
Parser->>Crawler : 返回处理后的Issue
alt 数据为空或达到最大页数
Crawler->>Crawler : 结束分页
else 还有更多数据
Crawler->>Crawler : page++
end
end
```

**图表来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L33-L74)

### 时间窗口控制

系统默认抓取最近7天内的Issues：

| 参数 | 值 | 说明 |
|------|----|----- |
| since参数 | 当前时间-7天 | 时间过滤条件 |
| 排序方式 | created | 按创建时间排序 |
| 排序方向 | desc | 降序排列 |
| 每页大小 | 100 | 最大页面大小 |

### MAX_PAGES配置

系统通过MAX_PAGES配置项控制单次抓取的最大深度：

**章节来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L33-L74)
- [config.py](file://config.py#L16-L16)

## 数据交互模式

### 主管道初始化流程

GitHub爬虫通过主管道进行统一管理和调度：

```mermaid
sequenceDiagram
participant MP as FeedbackPipeline
participant GC as GitHubCrawler
participant Config as 配置系统
participant DB as 数据库
MP->>Config : 加载全局配置
Config->>MP : 返回配置信息
MP->>MP : 构建平台特定配置
MP->>GC : 初始化GitHubCrawler
GC->>GC : 设置认证令牌
GC->>GC : 配置HTTP会话
Note over MP,DB : 抓取周期执行
MP->>GC : 执行crawl()方法
GC->>GC : 遍历仓库列表
GC->>GC : 抓取Issues数据
GC->>GC : 负面内容识别
GC->>MP : 返回处理后的数据
MP->>DB : 存储负面反馈
```

**图表来源**
- [main_pipeline.py](file://main_pipeline.py#L37-L67)
- [github_crawler.py](file://crawlers/github_crawler.py#L19-L31)

### 数据流转结构

系统采用流水线架构，各组件职责明确：

| 组件 | 职责 | 输入 | 输出 |
|------|------|------|------|
| GitHubCrawler | Issues抓取 | 配置信息 | 原始Issue数据 |
| TextAnalyzer | 内容分析 | Issue数据 | 分析结果 |
| SolutionGenerator | 方案生成 | 分析结果 | 解决方案 |
| DatabaseManager | 数据存储 | 处理后数据 | 数据库记录 |

**章节来源**
- [main_pipeline.py](file://main_pipeline.py#L37-L67)
- [main_pipeline.py](file://main_pipeline.py#L72-L138)

## 常见问题排查

### API配额耗尽

**症状表现**:
- 请求返回403 Forbidden状态码
- 响应头包含`X-RateLimit-Remaining: 0`
- 错误消息："API rate limit exceeded"

**排查步骤**:
1. 检查GITHUB_TOKEN配置
2. 验证令牌权限范围
3. 查看当前配额使用情况
4. 实施指数退避策略

**解决方案**:
```mermaid
flowchart TD
Error[API配额耗尽] --> CheckToken{验证TOKEN}
CheckToken --> |无效| UpdateToken[更新有效TOKEN]
CheckToken --> |有效| CheckScope{检查权限范围}
CheckScope --> |不足| UpdateScope[更新权限范围]
CheckScope --> |足够| Wait[等待配额重置]
UpdateToken --> Retry[重新尝试]
UpdateScope --> Retry
Wait --> Retry
```

### 仓库访问权限不足

**症状表现**:
- 请求返回404 Not Found
- 请求返回403 Forbidden
- 无法访问私有仓库

**排查步骤**:
1. 验证仓库URL格式
2. 检查仓库公开状态
3. 确认访问令牌权限
4. 验证组织成员身份

### 网络连接问题

**常见原因**:
- 网络防火墙拦截
- DNS解析失败
- SSL证书验证错误

**诊断方法**:
1. 使用curl测试API连通性
2. 检查系统代理设置
3. 验证SSL证书有效性

### 错误日志定位

系统提供详细的日志记录机制：

| 日志级别 | 记录内容 | 示例 |
|----------|----------|------|
| ERROR | API请求失败 | "抓取仓库 failed: 403 Forbidden" |
| INFO | 抓取进度 | "从抓取到个负面Issue" |
| WARNING | 配置警告 | "未配置GitHub Token" |

**章节来源**
- [github_crawler.py](file://crawlers/github_crawler.py#L28-L30)
- [github_crawler.py](file://crawlers/github_crawler.py#L71-L72)

## 总结

GitHub爬虫作为Comate负向反馈管理系统的核心组件，展现了优秀的工程实践：

### 技术亮点

1. **模块化设计**: 清晰的类层次结构和职责分离
2. **智能识别**: 多维度的负面内容识别算法
3. **容错机制**: 完善的错误处理和重试策略
4. **性能优化**: 智能的分页控制和频率限制处理

### 最佳实践

1. **配置管理**: 采用环境变量和集中式配置
2. **日志记录**: 详细的错误追踪和调试信息
3. **测试覆盖**: 完整的单元测试和集成测试
4. **文档维护**: 清晰的代码注释和使用说明

### 扩展建议

1. **缓存机制**: 实现本地缓存减少API调用
2. **并发处理**: 支持多线程/异步抓取
3. **监控告警**: 集成监控系统及时发现问题
4. **数据备份**: 实现数据备份和恢复机制

该爬虫系统为开发者提供了可靠的问题反馈收集能力，通过智能化的内容分析和优先级评估，有效支持产品改进和用户体验优化。