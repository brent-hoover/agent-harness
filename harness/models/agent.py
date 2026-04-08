import json
from pydantic import BaseModel
from openai import OpenAI
from .tool import Tool
import logging


logger = logging.getLogger(__name__)


class SystemPrompt(BaseModel):
    identity: str
    capabilities: list[str] = []
    constraints: list[str] = []
    skills: list[str] = []


class ModelSettings(BaseModel):
    base_url: str
    api_key: str | None = None
    model: str


class Provider(BaseModel):
    name: str
    model_settings: ModelSettings


class Agent:
    def __init__(
        self,
        handle: str,
        provider: Provider,
        system_prompt: SystemPrompt,
        role: str,
        context: str,
        tools: list[Tool] = [],
    ):
        self.handle = handle
        self.provider = provider
        self.system_prompt = system_prompt
        self.role = role
        self.context = context
        self.tools = tools
        self.tool_map = {t.function.name: t.handler for t in tools}
        self.tools_schema = [t.model_dump(exclude={"handler"}) for t in tools]
        self.client = OpenAI(
            api_key=provider.model_settings.api_key,
            base_url=provider.model_settings.base_url,
        )
        logger.info(f"Initialized agent {handle} with {len(tools)} tools")

    def ping(self) -> str:
        response = self.client.chat.completions.create(
            model=self.provider.model_settings.model,
            messages=[{"role": "user", "content": "ping"}],
            max_completion_tokens=5,
        )
        return f"pong {self.handle}: {response.choices[0].message.content}"

    def run(self, message: str) -> str:
        messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": message},
        ]
        logger.debug(f" {messages}")
        while True:
            response = self.client.chat.completions.create(
                model=self.provider.model_settings.model,
                messages=messages,
                tools=self.tools_schema,
                tool_choice="auto",
            )
            print(response)
            print('\n')
            choice = response.choices[0]
            print(choice)
            print('\n')
            if choice.finish_reason == "tool_calls":
                print(f"Tool call: {choice.message.tool_calls}")
                messages.append(choice.message)
                for tool_call in choice.message.tool_calls:
                    result = self._dispatch(tool_call.function.name, tool_call.function.arguments)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result),
                    })
            else:
                return choice.message.content

    def _build_system_prompt(self) -> str:
        return "\n\n".join([
            self.system_prompt.identity,
            ", ".join(self.system_prompt.capabilities),
            ", ".join(self.system_prompt.constraints),
        ])

    def _dispatch(self, name: str, arguments: str) -> str:
        args = json.loads(arguments)
        if name not in self.tool_map:
            raise ValueError(f"Unknown tool: {name}")
        return self.tool_map[name](args)
