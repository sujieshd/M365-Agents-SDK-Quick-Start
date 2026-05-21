# M365 Agents SDK Quick Start

本项目为 Microsoft 365 Agents SDK 的 Python 快速入门示例，支持本地 Playground 调试，并可作为自定义代理层对接 Azure AI Foundry Agent。

## 目录结构

- app.py              —— 主入口，定义 Agent 逻辑
- start_server.py     —— 启动 HTTP 服务
- README.md           —— 本说明文档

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
# 安装 SDK
pip install microsoft-agents-hosting-aiohttp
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

### 5. 常见报错与解决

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

- **401/403 权限错误（对接 Foundry Agent 时）**
  - 检查本机已 `az login`，并有 Foundry User 角色

- **404 Not Found**
  - 检查 Foundry Project Endpoint 是否正确

### 6. 对接 Azure AI Foundry Agent（可选）

- 安装依赖
  ```sh
  pip install "azure-ai-projects>=2.0.0" azure-identity
  ```
- 设置环境变量
  ```sh
  $env:AZURE_AI_PROJECT_ENDPOINT="你的endpoint"
  $env:AZURE_AI_AGENT_NAME="你的agent名"
  ```
- 在 `app.py` 的 `on_message` 里调用 Foundry Agent，参考如下代码：

    ```python
    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential
    import os
    import asyncio

    def call_foundry_agent(user_text: str) -> str:
        endpoint = os.environ["AZURE_AI_PROJECT_ENDPOINT"]
        agent_name = os.environ["AZURE_AI_AGENT_NAME"]
        with (
            DefaultAzureCredential() as credential,
            AIProjectClient(endpoint=endpoint, credential=credential) as project_client,
            project_client.get_openai_client() as openai_client,
        ):
            conversation = openai_client.conversations.create(
                items=[{"type": "message", "role": "user", "content": user_text}]
            )
            response = openai_client.responses.create(
                conversation=conversation.id,
                extra_body={"agent_reference": {"name": agent_name, "type": "agent_reference"}},
            )
            return response.output_text or "Foundry agent returned empty output."

    @AGENT_APP.activity("message")
    async def on_message(context: TurnContext, _):
        user_text = context.activity.text or ""
        reply = await asyncio.to_thread(call_foundry_agent, user_text)
        await context.send_activity(reply)
    ```

---

如需进一步自动化（如用 GitHub CLI 或 API），请告知。你可以先按上述步骤操作，有问题随时问我！
