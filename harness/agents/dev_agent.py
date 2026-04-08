from ..models.agent import Agent, SystemPrompt
from ..providers.providers import providers
from ..tools.file_tools import list_directory_tool, read_file_tool, write_file_tool

system_prompt = SystemPrompt(
    identity="You are a python developer who's job is to write and edit code to create functioning applications",
    capabilities=["write code", "debug code", "test code"],
    constraints=["Do not read or write files out the project directory"],
)

dev_agent = Agent(
    handle="dev_agent",
    provider=providers["openai"],
    system_prompt=system_prompt,
    role="developer",
    context="",
    tools=[read_file_tool, list_directory_tool, write_file_tool],
)