"""LLMClient — interface trừu tượng cho mọi LLM (mock, cloud, edge).

Tuần 2: dùng MockLLM để test loop không cần GPU/API.
Tuần 3: cắm CloudLLM (OpenAI/Gemini).
Tuần 4: cắm EdgeLLM (llama.cpp).
Tuần 5: router entropy chọn client nào cho từng bước.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMResponse:
    """Kết quả một lần gọi LLM."""

    text: str
    entropy: float | None = None  # Độ bất định trung bình của token (nếu có)
    latency_ms: float = 0.0
    model_name: str = "unknown"
    source: str = "unknown"  # "edge" | "cloud" | "mock"


class LLMClient(ABC):
    """Interface chung cho mọi LLM client.

    Mọi implementation phải có:
    - generate(): nhận prompt, trả về LLMResponse
    - name: định danh cho logging
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Tên định danh, ví dụ: 'openai:gpt-4o-mini', 'llama:qwen2.5-1.5b'."""
        ...

    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 512) -> LLMResponse:
        """Sinh text từ prompt."""
        ...


class MockLLM(LLMClient):
    """Mock LLM cho testing — trả về response định trước.

    Dùng để test toàn bộ loop không cần GPU, không cần API.
    """

    def __init__(self, responses: list[str] | None = None, source: str = "mock") -> None:
        self._responses = responses or ["Final Answer: Đây là câu trả lời mẫu."]
        self._index = 0
        self._source = source

    @property
    def name(self) -> str:
        return f"mock:{self._source}"

    def generate(self, prompt: str, max_tokens: int = 512) -> LLMResponse:
        text = self._responses[self._index % len(self._responses)]
        self._index += 1
        return LLMResponse(
            text=text,
            entropy=0.2,  # Giả lập entropy thấp
            latency_ms=10.0,
            model_name="mock",
            source=self._source,
        )
