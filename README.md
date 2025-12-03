# OODaiP聊天室

一个基于Flask和Socket.IO的实时聊天室应用，支持用户登录、实时消息、在线用户列表和AI助手功能。

## 功能特性

### 基础功能
- ✅ 用户登录/注销（固定密码认证）
- ✅ 实时消息发送与接收
- ✅ 在线用户列表展示
- ✅ 用户加入/离开通知

### AI助手功能
- ✅ @成小理AI助手
- ✅ 流式响应支持
- ✅ 自然语言交互

## 技术栈

### 后端
- Python 3.11+
- Flask 2.0+
- Flask-SocketIO
- Eventlet（异步服务器）
- OpenAI Python SDK

### 前端
- HTML5/CSS3
- JavaScript
- Socket.IO Client

## 安装与启动

### 1. 环境准备

确保已安装Python 3.11或更高版本。

### 2. 克隆项目

```bash
git clone <项目地址>
cd <项目目录>
```

### 3. 创建虚拟环境

```bash
# Windows
python -m venv venv

# macOS/Linux
python3 -m venv venv
```

### 4. 激活虚拟环境

```bash
# Windows (CMD)
venv\Scripts\activate.bat

# Windows (PowerShell)
venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
```

### 5. 安装依赖

```bash
pip install flask flask-socketio eventlet openai
```

### 6. 启动服务器

```bash
python app.py
```

服务器将在 `http://0.0.0.0:5000` 启动。

## 配置说明

项目配置主要通过 `config.py` 文件进行管理：

```python
# 服务器配置
SERVERS = [
    {"id": "server1", "name": "服务器1", "url": "ws://localhost:5000"},
    {"id": "server2", "name": "服务器2", "url": "ws://localhost:5001"},
    {"id": "server3", "name": "服务器3", "url": "ws://localhost:5002"}
]

# 固定密码
FIXED_PASSWORD = "123456"

# 应用配置
SECRET_KEY = "oodaip_chat_secret_key_2024"
```

### AI助手配置

在 `app.py` 中配置OpenAI客户端：

```python
from openai import OpenAI

# 配置OpenAI客户端
client = OpenAI(
    api_key="your_api_key",
    base_url="https://api.siliconflow.cn/v1"
)
```

## 开发指南

### 项目结构

```
.
├── app.py              # 主应用文件
├── config.py           # 配置文件
├── templates/
│   ├── login.html      # 登录页面
│   └── chat.html       # 聊天页面
├── static/             # 静态资源目录
├── venv/              # 虚拟环境
└── README.md          # 项目说明
```

### 核心功能开发

#### 1. 用户认证

用户认证通过固定密码实现，在 `app.py` 的 `/login` 路由中处理：

```python
@app.route('/login', methods=['POST'])
def login():
    # 密码验证逻辑
```

#### 2. 实时消息

实时消息通过Socket.IO实现，主要事件包括：
- `connect`：客户端连接
- `join_room`：用户加入房间
- `send_message`：发送消息
- `disconnect`：客户端断开连接

#### 3. AI助手功能

AI助手功能在 `handle_send_message` 函数中处理，当检测到 `@成小理` 命令时，调用OpenAI API获取响应：

```python
if '@成小理' in message:
    # 提取用户问题
    # 调用OpenAI API
    # 发送响应
```

### 前端开发

聊天界面的主要逻辑在 `chat.html` 中，包括：
- WebSocket连接建立
- 消息发送与接收
- 在线用户列表更新
- 流式响应处理

## 使用说明

### 登录
1. 打开浏览器访问 `http://localhost:5000`
2. 输入用户名和默认密码 `123456`
3. 选择服务器（默认选择第一个）
4. 点击"登录"按钮

### 发送消息
1. 在消息输入框中输入内容
2. 点击"发送"按钮或按Enter键

### 使用AI助手
1. 在消息输入框中输入 `@成小理 + 你的问题`
2. 例如：`@成小理 如何学习Python？`
3. 等待AI助手的流式响应

### 注销
点击右上角的"注销"按钮退出聊天室

## 注意事项

1. **Eventlet警告**：项目使用的Eventlet库已被标记为过时，建议未来迁移到其他异步框架（如asyncio + uvicorn）

2. **API密钥安全**：确保不要将OpenAI API密钥提交到版本控制系统

3. **多服务器配置**：配置文件中定义了3个服务器，但默认只启动第一个（端口5000），如需使用其他服务器，需要修改启动参数

4. **调试模式**：生产环境部署时，请关闭调试模式

## 后续开发建议

### 功能扩展
- [ ] 实现用户注册功能
- [ ] 添加私聊功能
- [ ] 支持文件上传
- [ ] 添加消息历史记录
- [ ] 实现更多@命令功能（@音乐一下、@电影等）

### 技术优化
- [ ] 迁移到asyncio + uvicorn替代Eventlet
- [ ] 使用数据库存储用户信息和消息历史
- [ ] 添加用户认证机制（替代固定密码）
- [ ] 实现负载均衡支持多服务器部署

### 界面改进
- [ ] 响应式设计适配移动端
- [ ] 添加更多主题选项
- [ ] 优化消息排版和样式

## 故障排除

### 服务器启动失败
- 检查端口是否被占用：`netstat -ano | findstr :5000`
- 确保所有依赖已正确安装：`pip install -r requirements.txt`
- 检查Python版本是否符合要求

### AI助手无响应
- 检查OpenAI API密钥是否正确
- 检查网络连接是否正常
- 查看服务器日志获取详细错误信息

### 实时消息不工作
- 检查浏览器WebSocket支持
- 确保服务器已正确启动
- 查看浏览器控制台是否有错误信息

## 许可证

MIT License
"# OODaiP-" 
