# 结伴旅行智能匹配与协同管理系统 — 系统架构与设计文档

## 1. 技术架构总览

系统采用前后端分离架构，围绕 **“需求发布 → 智能匹配 → 团队组建 → 行程规划 → 协同出行 → 评价反馈”** 完整业务闭环设计。

```mermaid
flowchart TB
    subgraph Frontend["前端层 (Vue 3 + TypeScript + Vite)"]
        UI["Element Plus 组件库"]
        Charts["ECharts 数据可视化"]
        Store["Pinia 状态管理 + Vue Router (RBAC)"]
    end

    subgraph Backend["后端层 (FastAPI + Python 3.13)"]
        API["RESTful API 路由层 (14个核心模块)"]
        Auth["JWT 认证 & RBAC 权限控制"]
        Service["业务服务层 (Services)"]
        Algo["核心算法引擎 (多维匹配 + 多约束组队优化)"]
        LLM["DeepSeek AI 服务层 (Prompt工程 + JSON校验 + Mock降级)"]
    end

    subgraph Data["数据与外部服务层"]
        MySQL[("MySQL 5.7 (utf8mb4)")]
        DeepSeek["DeepSeek API (OpenAI 兼容接口)"]
    end

    Frontend -->|HTTP/JSON + Bearer Token| API
    API --> Auth
    API --> Service
    Service --> Algo
    Service --> LLM
    Service --> MySQL
    LLM --> DeepSeek
```

## 2. 14 个核心模块与数据表映射

| 编号 | 模块名称 | 后端路由前缀 | 核心数据表 | 所属阶段 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 用户与权限管理 | `/api/v1/auth`, `/api/v1/users` | `users` | Phase 1 |
| 2 | 旅行偏好画像 | `/api/v1/preferences` | `user_preferences` | Phase 1 |
| 3 | 假期时间管理 | `/api/v1/vacations` | `user_vacations` | Phase 1 |
| 4 | 旅行计划发布 | `/api/v1/plans` | `travel_plans` | Phase 1 |
| 5 | AI 需求解析 | `/api/v1/ai/parse-demand` | `ai_parse_logs`, `travel_plans` | Phase 2 |
| 6 | 旅游目的地管理 | `/api/v1/destinations` | `destinations`, `attractions` | Phase 1 |
| 7 | 智能伙伴推荐 | `/api/v1/matching/partners` | `match_recommendations` | Phase 2 |
| 8 | 多约束智能组队 | `/api/v1/matching/teams` | `teams`, `team_members` | Phase 2 |
| 9 | 团队招募管理 | `/api/v1/teams/{id}/applications` | `team_applications`, `team_members` | Phase 2 |
| 10 | AI 行程规划 | `/api/v1/teams/{id}/itineraries` | `itineraries`, `itinerary_items` | Phase 4 |
| 11 | 团队费用管理 | `/api/v1/teams/{id}/expenses` | `team_expenses` | Phase 4 |
| 12 | 团队协商管理 | `/api/v1/teams/{id}/collab` | `team_messages`, `team_votes`, `team_vote_records` | Phase 4 |
| 13 | 安全与信用管理 | `/api/v1/safety`, `/api/v1/credits` | `safety_reports`, `credit_logs` | Phase 4 |
| 14 | 旅行评价与统计 | `/api/v1/reviews`, `/api/v1/analytics` | `trip_reviews` + 全局聚合统计 | Phase 4 |

## 3. 核心算法与 AI 能力设计摘要

### 3.1 AI 需求解析（DeepSeek LLM）
- **输入**：用户自然语言描述（如“五一想去云南大理丽江玩5天，预算4000以内，喜欢拍照和慢节奏，想找2-3个不抽烟的搭子”）。
- **处理**：系统 Prompt 注入结构化 JSON Schema 约束与字段枚举，调用 DeepSeek Chat API；使用 Pydantic 严格校验输出并自动重试/降级。
- **记录**：所有调用写入 `ai_parse_logs`（耗时 ms、模型名、成功状态），直接用于论文性能测试与准确率统计。

### 3.2 多维偏好伙伴匹配度模型
给定两个出行计划 $p_i, p_j$ 及对应用户画像 $u_i, u_j$，综合匹配度定义为加权融合：
$$S(i, j) = w_t S_{\text{time}} + w_b S_{\text{budget}} + w_r S_{\text{interest}} + w_h S_{\text{habit}}$$
- **时间重合度** $S_{\text{time}}$：基于日期区间交集与并集（IoU）及假期弹性天数计算。
- **预算兼容度** $S_{\text{budget}}$：基于预算区间的重叠比例与均值偏差衰减计算。
- **兴趣相似度** $S_{\text{interest}}$：基于兴趣标签向量的余弦相似度 / Jaccard 相似度。
- **习惯契合度** $S_{\text{habit}}$：旅行节奏、住宿偏好、作息、吸烟容忍度等硬/软约束评分。
- **可解释性**：返回各维度得分与自然语言推荐理由（或交由 LLM 润色）。

### 3.3 多约束智能组队优化算法
- **目标**：在满足人数约束 $[k_{\min}, k_{\max}]$、最低时间交集天数 $\Delta t \ge \tau$、成员信用分阈值与预算兼容约束下，最大化团队整体兼容性（融合平均两两匹配度与最小短板匹配度，防止“木桶效应”）。
- **实现**：提供可切换的基线算法（随机组队、单维贪心）与核心优化算法（多约束启发式局部搜索 / 遗传算法），并在 `backend/experiments/` 中提供批量模拟评估脚本。

## 4. 核心状态机定义

- **旅行计划 (`travel_plans.status`)**：`draft` → `open` → `matched` → `completed` / `cancelled`
- **旅行团队 (`teams.status`)**：`recruiting` → `formed` → `traveling` → `completed` / `disbanded`
- **招募申请 (`team_applications.status`)**：`pending` → `approved` / `rejected` / `cancelled`
- **举报工单 (`safety_reports.status`)**：`pending` → `reviewing` → `resolved` / `dismissed`
