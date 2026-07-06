# 🏢 CPO Agent — 首席产品官

> 把模糊的产品想法，变成结构化、可执行的 PRD。

## 这是什么？

CPO Agent 是你 Multi-Agent 工作室的第一个 Agent。输入一段需求描述，它会输出一份完整的 **PRD（产品需求文档）**，包含：

- 一句话定位 & 目标用户
- 核心价值主张
- 用户故事（P0/P1/P2 优先级）
- 功能模块拆解 & 依赖关系
- 验收标准
- 非功能需求 & 技术约束
- 下一步建议

## 快速开始

### 1️⃣ 安装

**Windows（推荐用 PowerShell）：**
```powershell
.\setup.ps1
```

**Windows（CMD）：**
```
setup.bat
```

**或手动安装：**
```bash
pip install -r requirements.txt
```

> ⚠️ **编码说明**：如果 CMD 下 .bat 文件显示乱码，请改用 PowerShell（右键 → 用 PowerShell 运行），或在 CMD 中先执行 `chcp 65001` 再运行。

### 2️⃣ 配置 API Key

CPO Agent 使用 DeepSeek V4 Pro，需要设置 API Key：

**方式一：环境变量（推荐）**
```powershell
$env:DEEPSEEK_KEY = "sk-你的Key"
```
或在 CMD：
```cmd
set DEEPSEEK_KEY=sk-你的Key
```

**方式二：系统环境变量（永久生效）**
- 按 Win+R → `sysdm.cpl` → 高级 → 环境变量
- 新建 `DEEPSEEK_KEY` = `sk-你的Key`

**方式三：自动继承 Hermes 配置**
如果已经在 Hermes 中配置了 `DEEPSEEK_KEY`，CPO Agent 会自动读取。

### 3️⃣ 启动 Web 界面

**Windows（推荐用 PowerShell）：**
```powershell
.\run.ps1
```

**或 CMD：**
```
run.bat
```

**或直接：**
```bash
streamlit run cpo_dashboard.py
```

浏览器打开 http://localhost:8501

### 4️⃣ 命令行模式

```bash
python cpo_agent.py "我想做一个面向小团队的项目管理工具"
```

也支持交互模式（不带参数运行）：
```bash
python cpo_agent.py
```

## 项目结构

```
cpo-agent/
├── cpo_agent.py          # CPO Agent 核心模块
├── cpo_dashboard.py      # Streamlit Web 界面
├── requirements.txt      # Python 依赖
├── setup.bat             # Windows 安装脚本
├── run.bat               # Windows 启动脚本
├── README.md             # 本文件
└── prd_output/           # PRD 输出目录（自动创建）
```

## 后续计划

CPO 是 Multi-Agent 工作室的第一个角色。后续将逐步添加：

- 🔧 **CTO** — 技术方案设计
- 🏗️ **架构师** — 系统架构设计
- 💻 **程序员** — 编码实现
- 🎨 **设计师** — UI/UX 设计
- 🏢 **CEO** — 决策 & 协调

## 技术说明

- 基于 DeepSeek V4 Pro（OpenAI 兼容 API）
- 响应式暗色主题 Web 界面
- 支持 PRD 保存到本地文件
- Token 用量 & 成本估算
- 历史记录管理
