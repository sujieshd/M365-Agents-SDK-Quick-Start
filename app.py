# app.py
import asyncio
import json
from functools import lru_cache
from pathlib import Path

from microsoft_agents.hosting.core import (
    AgentApplication,
    TurnState,
    TurnContext,
    MemoryStorage,
    AgentAuthConfiguration,
)
from microsoft_agents.hosting.aiohttp import CloudAdapter
from openai import OpenAI
from openai import OpenAIError

from start_server import start_server


APP_SETTINGS_PATH = Path(__file__).with_name("appsettings.json")
AZURE_OPENAI_SECTION = "AzureOpenAI"


AGENT_APP = AgentApplication[TurnState](
    storage=MemoryStorage(), adapter=CloudAdapter()
)


@lru_cache(maxsize=1)
def _load_azure_openai_settings() -> dict:
    if not APP_SETTINGS_PATH.exists():
        raise RuntimeError(
            f"Missing configuration file: {APP_SETTINGS_PATH.name}."
        )

    try:
        with APP_SETTINGS_PATH.open("r", encoding="utf-8") as file:
            settings = json.load(file)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"Invalid JSON in {APP_SETTINGS_PATH.name}: {error.msg}"
        ) from error

    azure_openai = settings.get(AZURE_OPENAI_SECTION)
    if not isinstance(azure_openai, dict):
        raise RuntimeError(
            f"{APP_SETTINGS_PATH.name} must contain an object named {AZURE_OPENAI_SECTION}."
        )

    return azure_openai


def _get_required_setting(settings: dict, name: str) -> str:
    value = str(settings.get(name, "")).strip()
    if not value:
        raise RuntimeError(f"Missing required setting: {AZURE_OPENAI_SECTION}.{name}")
    return value


def _get_optional_float(settings: dict, name: str) -> float | None:
    value = settings.get(name)
    if value in (None, ""):
        return None

    try:
        return float(value)
    except ValueError as error:
        raise RuntimeError(
            f"Invalid float value for {AZURE_OPENAI_SECTION}.{name}: {value}"
        ) from error


def _get_optional_int(settings: dict, name: str) -> int | None:
    value = settings.get(name)
    if value in (None, ""):
        return None

    try:
        return int(value)
    except ValueError as error:
        raise RuntimeError(
            f"Invalid integer value for {AZURE_OPENAI_SECTION}.{name}: {value}"
        ) from error


def _create_foundry_client() -> tuple[OpenAI, str]:
    settings = _load_azure_openai_settings()
    endpoint = _get_required_setting(settings, "endpoint").rstrip("/") + "/"
    model = _get_required_setting(settings, "model")
    api_key = _get_required_setting(settings, "apiKey")

    client = OpenAI(
        api_key=api_key,
        base_url=endpoint,
    )
    return client, model


def call_foundry_model(user_text: str) -> str:
    client, model = _create_foundry_client()
    settings = _load_azure_openai_settings()
    system_prompt = str(
        settings.get(
            "systemPrompt",
            "You are a concise and helpful assistant for Microsoft 365 agent conversations.",
        )
    ).strip()
    temperature = _get_optional_float(settings, "temperature")
    max_tokens = _get_optional_int(settings, "maxOutputTokens")

    request_args = {
        "model": model,
        "instructions": system_prompt,
        "input": user_text,
    }
    if temperature is not None:
        request_args["temperature"] = temperature
    if max_tokens is not None:
        request_args["max_output_tokens"] = max_tokens

    try:
        response = client.responses.create(**request_args)
    except OpenAIError as error:
        message = str(error)
        raise RuntimeError(f"Azure AI Foundry request failed: {message}") from error

    output_text = getattr(response, "output_text", "")
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    return "Azure AI Foundry returned an empty response."


async def _help(context: TurnContext, _: TurnState):
    await context.send_activity(
        "Welcome to the Azure AI Foundry agent sample. "
        "Type /help for help or send a message to call your configured model."
    )


AGENT_APP.conversation_update("membersAdded")(_help)
AGENT_APP.message("/help")(_help)


@AGENT_APP.activity("message")
async def on_message(context: TurnContext, _):
    user_text = (context.activity.text or "").strip()
    if not user_text:
        await context.send_activity("Please send a non-empty message.")
        return

    try:
        reply = await asyncio.to_thread(call_foundry_model, user_text)
    except Exception as error:
        await context.send_activity(str(error))
        return

    await context.send_activity(reply)


if __name__ == "__main__":
    try:
        start_server(AGENT_APP, AgentAuthConfiguration(anonymous_allowed=True))
    except Exception as error:
        raise error
