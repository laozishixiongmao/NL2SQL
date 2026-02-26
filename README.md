# NL2SQL 系统

一个基于大语言模型的自然语言转SQL系统，支持模型微调和优化。

## 功能特性

- **自然语言转SQL**: 将自然语言查询转换为对应的SQL语句
- **多提示词模板**: 支持基础、结构化、少样本、RAG等多种提示词模板
- **模型微调**: 提供可视化界面进行模型微调
- **自定义SQL执行**: 支持直接执行自定义SQL语句
- **性能评估**: 提供模型准确率等评估指标
- **数据集管理**: 支持训练集和测试集的划分管理

## 技术架构

- **前端**: Vue 3 + Element Plus + Vue Router
- **后端**: Python Flask + Ollama API
- **数据库**: SQLite
- **模型**: Ollama支持的大语言模型（如qwen2.5-coder）

## 快速开始

### 环境准备

1. 安装Python 3.8+
2. 安装Node.js
3. 安装Ollama
4. 下载模型: `ollama pull qwen2.5-coder:3b`

### 启动步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd nl2sql
   ```

2. **安装Python依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **安装前端依赖**
   ```bash
   cd frontend
   npm install
   ```

4. **启动服务**
   ```bash
   # 启动Ollama服务（在新终端）
   ./start_ollama.bat
   
   # 启动后端API服务（在新终端）
   python api_server.py
   
   # 启动前端服务（在新终端）
   cd frontend && npm run dev
   ```

5. **访问应用**
   - 前端: http://localhost:3000
   - 后端API: http://localhost:5000

## 使用说明

### 主页功能

- **自然语言查询**: 输入自然语言问题
- **SQL生成**: 自动生成对应的SQL语句
- **SQL执行**: 执行生成的SQL并查看结果
- **自定义SQL执行**: 直接执行手写的SQL语句

### 测试页面

- **训练集可视化**: 查看和浏览训练数据
- **批量测试**: 对训练集进行批量SQL生成测试
- **准确率计算**: 计算模型在测试集上的准确率

### 微调页面

- **参数配置**: 设置微调参数（模型、轮数、学习率等）
- **数据集管理**: 查看训练集和测试集统计
- **微调控制**: 启动、停止微调过程
- **模型评估**: 评估微调后模型性能

## 模型微调

### 数据准备

系统已自动将数据划分为：
- 训练集: 80% 数据
- 测试集: 20% 数据

### 微调流程

1. 在微调页面设置参数
2. 点击"开始微调"启动过程
3. 监控微调进度和日志
4. 微调完成后评估模型性能

## API 接口

### 主要端点

- `GET /api/health`: 系统健康检查
- `POST /api/generate-sql`: 生成SQL语句
- `POST /api/execute-sql`: 执行SQL语句
- `POST /api/execute-custom-sql`: 执行自定义SQL语句
- `GET /api/model-config`: 获取模型配置
- `POST /api/model-config`: 更新模型配置
- `GET /api/dataset/stats`: 获取数据集统计
- `POST /api/finetune/start`: 开始微调
- `POST /api/evaluate`: 评估模型性能

## 配置选项

### 模型参数

- **Temperature**: 控制生成的随机性 (0.0-1.0)
- **Top-P**: 核采样参数 (0.0-1.0)
- **Max Tokens**: 最大生成token数
- **Presence Penalty**: 重复惩罚参数
- **Frequency Penalty**: 频率惩罚参数

### 提示词模板

- **Basic**: 基础提示词模板
- **Structured**: 结构化提示词模板
- **Few-Shot**: 少样本提示词模板
- **RAG**: 检索增强生成模板

## 项目结构

```
nl2sql/
├── api_server.py          # 后端API服务器
├── start_ollama.bat       # 启动Ollama服务
├── start_all_services.bat # 一键启动所有服务
├── core/                  # 核心功能模块
│   ├── ollama_client.py   # Ollama客户端
│   └── nl2sql_ollama.py   # NL2SQL核心类
├── data/                  # 数据文件
│   └── european_football_1/ # 欧洲足球数据集
├── frontend/              # 前端项目
│   ├── src/
│   │   ├── App.vue        # 主应用组件
│   │   ├── Home.vue       # 主页组件
│   │   ├── TestPage.vue   # 测试页面组件
│   │   ├── FinetunePage.vue # 微调页面组件
│   │   └── router/        # 路由配置
│   └── package.json       # 前端依赖
└── README.md              # 项目说明
```

## 常见问题

### 端口冲突

如果遇到端口冲突，检查并终止占用端口的进程：
```bash
# Windows
netstat -ano | findstr :11434
taskkill /PID <PID> /F
```

### 模型加载失败

确保Ollama服务正在运行且模型已下载：
```bash
ollama list
ollama run qwen2.5-coder:3b
```

## 贡献

欢迎提交Issue和Pull Request来改进项目。

## 许可证

[MIT License]