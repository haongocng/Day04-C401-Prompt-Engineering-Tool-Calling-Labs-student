from providers.openai_provider import OpenAIProvider
from providers.openrouter_provider import OpenRouterProvider
from providers.anthropic_provider import AnthropicProvider
from providers.gemini_provider import GeminiProvider
from providers.mimo_provider import MIMOProvider
from providers.nrouter_provider import NRouterProvider


def make_provider(name: str):
    if name == "openai":
        return OpenAIProvider()
    if name == "openrouter":
        return OpenRouterProvider()
    if name == "anthropic":
        return AnthropicProvider()
    if name == "gemini":
        return GeminiProvider()
    if name == "mimo":
        return MIMOProvider()
    if name == "nrouter":
        return NRouterProvider()
    raise ValueError(f"Unknown provider: {name}")
