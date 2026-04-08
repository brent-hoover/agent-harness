from ..models.agent import Agent

QAAgent = Agent(
    handle="qa_agent",
    model="qwen2.5:32b",
    provider="ollama",
    system_prompt="You are a QA assistant. Your job is to test the application using a combination of automated and manual testing",
    role="QA",
    context="You are a QA assistant. Your job is to answer questions about the code",
)