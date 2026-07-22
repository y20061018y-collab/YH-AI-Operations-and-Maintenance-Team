<<<<<<< HEAD
# 同行内容追踪助手

本地桌面 Web 应用，用于追踪和分析小红书同行内容。

## 功能

- 关键词/用户采集（OpenCLI + agent-reach）
- 内容采集库、数据概览、爆款/趋势分析
- DeepSeek AI 内容分析
- 标签库、素材库
- Excel/PDF 报告导出

## 环境要求

1. Python 3.11+
2. Node.js 18+
3. OpenCLI >= 1.8.6
4. Chrome 已登录小红书
5. DeepSeek API Key（可选，用于 AI 分析）

## 快速启动

```powershell
# 安装后端依赖
cd backend
python -m pip install -r requirements.txt

# 安装前端依赖
cd ../frontend
npm install

# 启动（两个终端）
cd ../backend
python run.py

cd ../frontend
npm run dev
```

或使用一键脚本：

```powershell
.\scripts\start.ps1
```

- 前端：http://localhost:5173
- 后端 API：http://127.0.0.1:8000

## 采集说明

采集通过 `opencli xiaohongshu` 实现（agent-reach 推荐桌面后端）：

```bash
opencli xiaohongshu search "关键词" -f yaml
opencli xiaohongshu note "NOTE_URL" -f yaml
opencli xiaohongshu user USER_ID -f yaml
```

在「内容采集库 → 导入数据」或「设置中心 → 数据采集配置」中发起采集任务。

## AI 配置

在「设置中心 → AI 模型配置」填写：

- API Key：DeepSeek API Key
- Base URL：`https://api.deepseek.com`
- 模型：`deepseek-chat`

## 环境自检

```bash
opencli xiaohongshu whoami -f yaml
agent-reach doctor --json   # 可选
curl http://127.0.0.1:8000/api/settings/health
```
=======
# YH-AI-Operations-and-Maintenance-Team
小红书爬虫数据分析
>>>>>>> f1bc623d27b99b321d546f87891d0fb8548c7e13
