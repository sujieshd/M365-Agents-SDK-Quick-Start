# M365 Agents SDK Quick Start

本项目为 Microsoft 365 Agents SDK 的 Python 快速入门示例，现已改为通过 Azure OpenAI / Azure AI Foundry 的 `openai/v1` 端点调用已部署的 model。

## 目录结构

- app.py              —— 主入口，定义 Agent 逻辑
- start_server.py     —— 启动 HTTP 服务
- README.md           —— 本说明文档
- requirements.txt    —— Python 依赖清单

## 快速开始

### 1. 环境准备

- Python 3.9+
- Node.js & npm（用于 Playground）
- VS Code 推荐安装 Python 扩展

### 2. 安装依赖

```sh
python -m venv .venv
# Windows
.venv\Scripts\activate
# 安装依赖
pip install -r requirements.txt
```

### 3. 启动 Agent 服务

```sh
python app.py
```
预期输出：
```
======== Running on http://localhost:3978 ========
(Press CTRL+C to quit)
```

### 4. 启动 Playground 测试

```sh
npm install -g @microsoft/teams-app-test-tool
teamsapptester
```
浏览器会自动打开 http://localhost:56150

### 5. 配置 Azure AI Foundry model

本项目现在从根目录的 [appsettings.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.json) 读取配置。

配置结构如下：

```json
{
  "AzureOpenAI": {
    "endpoint": "https://<your-resource>.openai.azure.com/openai/v1",
    "model": "your-deployment-name",
    "apiKey": "your-api-key",
    "systemPrompt": "You are a concise and helpful assistant for Microsoft 365 agent conversations.",
    "temperature": 0.2,
    "maxOutputTokens": 800
  }
}
```

字段说明：

- `endpoint`：Azure OpenAI / Foundry `openai/v1` 端点
- `model`：模型部署名
- `apiKey`：API Key
- `systemPrompt`：系统提示词
- `temperature`：采样温度
- `maxOutputTokens`：最大输出 token 数

如果你要新建配置，可以参考 [appsettings.example.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.example.json)。

### 6. 启动 Agent 服务

```sh
python app.py
```

预期输出：

```
======== Running on http://localhost:3978 ========
(Press CTRL+C to quit)
```

### 7. 启动 Playground 测试

```sh
npm install -g @microsoft/teams-app-test-tool
teamsapptester
```

浏览器会自动打开 http://localhost:56150

### 8. 常见报错与解决

- **Playground 发送消息无响应，Agent 终端报 500**
  - 终端报错内容类似：
    ```
    AttributeError: 'NoneType' object has no attribute 'ANONYMOUS_ALLOWED'
    ```
  - 解决方法：  
    在 `app.py` 启动时，`start_server` 的第二个参数必须传 `AgentAuthConfiguration(anonymous_allowed=True)`，不能传 `None`。  
    示例：
    ```python
    start_server(AGENT_APP, AgentAuthConfiguration(anonymous_allowed=True))
    ```

- **401/403 权限错误（调用 Foundry model 时）**
  - 检查 [appsettings.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.json) 里的 `apiKey` 是否正确

- **404 Not Found**
  - 检查 [appsettings.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.json) 里的 `endpoint` 是否为模型推理端点
  - 检查 [appsettings.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.json) 里的 `model` 是否与实际部署名一致

- **启动后返回 Missing required setting**
  - 检查 [appsettings.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.json) 里的 `endpoint`、`model`、`apiKey` 是否为空

### 9. 当前行为说明

- 用户发送到 `/api/messages` 的文本会被转发到 Azure AI Foundry model
- 模型响应会直接作为 agent 回复返回
- 当前实现使用 `openai` Python SDK 连接 Azure OpenAI / Foundry `openai/v1` 端点
- 当前实现从 [appsettings.json](c:/VSCode/FDE/M365%20Agents%20SDK/appsettings.json) 读取 endpoint、model、apiKey、temperature 等配置
- 当前实现使用 API Key 认证

---

如需我继续把 `.env` 自动加载、本地启动脚本或流式输出也接上，可以继续改。 
