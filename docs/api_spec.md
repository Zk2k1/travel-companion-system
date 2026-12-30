# RESTful API 接口规范 (v1)

基础路径：`/api/v1`  
鉴权方式：`Authorization: Bearer <JWT_TOKEN>`  
统一响应格式：
```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

## 1. 系统健康检查
- `GET /api/v1/health` — 返回服务状态、数据库连接状态与 DeepSeek 配置状态

## 2. 用户与权限管理（模块 1）
- `POST /api/v1/auth/register` — 用户注册
- `POST /api/v1/auth/login` — 登录并获取 JWT Token
- `GET /api/v1/users/me` — 获取当前用户信息
- `PUT /api/v1/users/me` — 更新个人资料
- `GET /api/v1/admin/users` — 管理员分页查询用户与状态管理（RBAC: admin）

## 3. 旅行偏好画像与假期时间（模块 2 & 3）
- `GET /api/v1/preferences/me` — 获取个人旅行偏好画像
- `PUT /api/v1/preferences/me` — 保存/更新个人偏好画像
- `GET /api/v1/vacations` — 获取个人假期列表
- `POST /api/v1/vacations` — 新增假期时间段
- `DELETE /api/v1/vacations/{id}` — 删除假期时间段

## 4. 旅游目的地管理（模块 6）
- `GET /api/v1/destinations` — 查询目的地列表（支持关键词、分类、热门筛选）
- `GET /api/v1/destinations/{id}` — 目的地详情及景点列表
- `POST /api/v1/admin/destinations` — 管理员新增目的地/景点

## 5. 旅行计划发布与 AI 需求解析（模块 4 & 5）
- `POST /api/v1/ai/parse-demand` — DeepSeek 自然语言需求解析为结构化约束
- `GET /api/v1/plans` — 浏览公开旅行计划（广场）
- `POST /api/v1/plans` — 发布新旅行计划
- `GET /api/v1/plans/{id}` — 查看计划详情
- `PUT /api/v1/plans/{id}` — 更新/关闭计划

## 6. 智能伙伴推荐与多约束组队（模块 7 & 8）
- `POST /api/v1/matching/partners` — 为指定计划计算 Top-K 匹配伙伴及可解释推荐理由
- `POST /api/v1/matching/teams` — 运行多约束组合优化算法生成最优团队方案

## 7. 团队招募管理（模块 9）
- `POST /api/v1/teams` — 创建旅行团队
- `GET /api/v1/teams` — 获取我的团队 / 招募中团队列表
- `POST /api/v1/teams/{team_id}/apply` — 提交入队申请或队长发送定向邀请
- `PUT /api/v1/teams/{team_id}/applications/{app_id}` — 审核申请（通过/拒绝）

## 8. AI 行程规划、费用与协商（模块 10, 11, 12）
- `POST /api/v1/teams/{team_id}/itineraries/generate` — DeepSeek AI 自动生成每日行程与冲突协调建议
- `PUT /api/v1/teams/{team_id}/itineraries/{id}` — 成员协同编辑行程明细
- `GET /api/v1/teams/{team_id}/expenses` — 获取账单列表与自动 AA 结算方案
- `POST /api/v1/teams/{team_id}/expenses` — 新增一笔团队费用
- `GET /api/v1/teams/{team_id}/messages` / `POST` — 团队协商消息与变更日志
- `POST /api/v1/teams/{team_id}/votes` / `POST .../cast` — 发起行程投票与表决

## 9. 安全信用与评价统计（模块 13 & 14）
- `POST /api/v1/safety/reports` — 提交用户举报
- `PUT /api/v1/admin/safety/reports/{id}` — 管理员处理举报并扣减信用分
- `POST /api/v1/reviews` — 提交行程后互评与信用反馈
- `GET /api/v1/analytics/overview` — 平台匹配效果、组队成功率、热门目的地统计大屏数据
