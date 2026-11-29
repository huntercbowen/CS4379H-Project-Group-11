from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMResponse:
    """Standardized response from an LLM provider."""

    provider: str
    model: str
    content: str
    elapsed_seconds: float

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    finish_reason: str | None = None
    response_id: str | None = None

class LLMProviderError(Exception):
    """Raised when an LLM request fails."""

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code

class LLMProvider(ABC):
    """Interface for supported LLM providers."""

    @abstractmethod
    def generate(self, prompt: str, model: str) -> LLMResponse:
        raise NotImplementedError