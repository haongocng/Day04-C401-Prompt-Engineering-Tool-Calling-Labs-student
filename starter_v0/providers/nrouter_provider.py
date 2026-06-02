from __future__ import annotations

import os

from providers.openai_provider import OpenAIProvider


class NRouterProvider(OpenAIProvider):
    """9Router uses an OpenAI-compatible Chat Completions surface."""

    def __init__(self) -> None:
        super().__init__(
            api_key_env="9_ROUTER_API_KEY",
            base_url=os.getenv("9ROUTER_BASE_URL", "http://localhost:20128/v1"),
            default_model=os.getenv("9ROUTER_MODEL", "oc/mimo-v2.5-free"),
        )
