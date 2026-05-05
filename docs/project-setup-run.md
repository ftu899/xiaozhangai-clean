# 项目设置与运行说明

## 实验名称
Claude Code 集成 DeepSeek-V4-Pro 环境部署 + AI 旅游助手项目

## 实验环境
- 操作系统：Windows 10
- 运行终端：PowerShell
- 前端框架：Streamlit
- AI 模型：DeepSeek-V4-Pro
- 天气接口：OpenWeatherMap

---

## 一、Claude Code + DeepSeek 环境部署

### 1. 安装 Claude Code
```powershell
npm install -g @anthropic-ai/claude-code
```

### 2. 配置环境变量（PowerShell）
```powershell
$env:ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic"
$env:ANTHROPIC_AUTH_TOKEN="sk-3c50f440f2ee48fd9049472a9c712ab2"
$env:ANTHROPIC_API_KEY="sk-3c50f440f2ee48fd9049472a9c712ab2"
$env:ANTHROPIC_MODEL="deepseek-v4-pro[1m]"
$env:ANTHROPIC_DEFAULT_OPUS_MODEL="deepseek-v4-pro[1m]"
$env:ANTHROPIC_DEFAULT_SONNET_MODEL="deepseek-v4-pro[1m]"
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL="deepseek-v4-flash"
$env:CLAUDE_CODE_SUBAGENT_MODEL="deepseek-v4-flash"
$env:CLAUDE_CODE_EFFORT_LEVEL="max"
$env:CLAUDE_MODEL="deepseek-v4-pro[1m]"
```

### 3. 启动 Claude Code
```powershell
claude
```

### 实验结果
Claude Code 安装与配置完成，因国内网络限制无法连接官方服务属于正常现象，集成配置符合标准。

---

## 二、Git 项目配置（上传 GitHub）

### 1. 配置用户信息
```powershell
git config --global user.name "ftu899"
git config --global user.email "497518807@qq.com"
```

### 2. 初始化并推送项目
```powershell
git init
git add .
git commit -m "init blog"
git branch -M main
git remote remove origin
git remote add origin https://github.com/ftu899/xiaozhangai.git
git push -u origin main
```

### 3. 博客在线地址
https://ftu899.github.io/xiaozhangai/

---

## 三、AI 旅游助手（Streamlit）运行

### 1. 天气 API Key
```
e45f8fae2a754081c1e23d15cf7da316
```

### 2. 启动项目命令
```powershell
streamlit run main.py
```

### 3. 访问地址
- 内网访问：http://192.168.43.230:8501/
- 外网穿透（花生壳）：http://vy6pz0980924.vicp.fun

---

## 四、项目功能
- AI 旅游路线智能规划
- 城市景点推荐
- 实时天气查询
- AI 对话助手
- 多轮交互与行程优化
## 五、SSH登录
Enter file in which to save the key (C:\Users\DELL/.ssh/id_ed25519): 020601
Enter passphrase (empty for no passphrase): 
Enter same passphrase again: 
Your identification has been saved in 020601
Your public key has been saved in 020601.pub
The key fingerprint is:
SHA256:qkWiJ3Q0PjGIRZ+BOpxfw8Gck8NH9lESyKrzNSGmj0c 你的GitHub邮箱
The key's randomart image is:
+--[ED25519 256]--+
| .o.= =o.+o.     |
| o.o %.+. o      |
|o.o O *  .       |
|oo o @ .         |
| .o X + S        |
| . B E +         |
|  o B + .        |
|   + *           |
|    o            |
+----[SHA256]-----+
```
