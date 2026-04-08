import os

from ..models.agent import ModelSettings, Provider

providers = {
"ollama:qwen2.5:32b":
    Provider(
        name="ollama:qwen2.5:32b",
        model_settings = ModelSettings(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        model="qwen2.5:32b"
        )
    ),
    "openai":
    Provider(
        name="gpt-5.4-mini",
        model_settings = ModelSettings(
            base_url="https://api.openai.com/v1",
            model="gpt-5.4-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
    )
}
