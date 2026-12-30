# 结伴旅行智能匹配与协同管理系统

基于 **FastAPI + Vue 3 + TypeScript + Element Plus + MySQL 5.7 + DeepSeek LLM** 的本科毕业设计项目。

## 快速启动

### 1. 初始化数据库（MySQL 5.7）
在 MySQL Workbench 或命令行中执行建表脚本：[docs/schema.sql](docs/schema.sql)。
然后编辑 `backend/.env`，填写本机 MySQL 密码与 DeepSeek API Key：
```env
MYSQL_PASSWORD=你的MySQL密码
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
```

### 2. 启动后端（FastAPI）
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
接口文档：http://127.0.0.1:8000/docs

### 3. 启动前端（Vue 3 + Vite）
```powershell
cd frontend
npm run dev
```
访问地址：http://localhost:5173
