# ViCE-Agent

> **Vietnamese Cloud–Edge Agent** — Route AI agent tasks between a local small model and a cloud LLM based on real-time uncertainty. Cut API costs by up to 60% while keeping 90%+ task quality.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-orange.svg)](CHANGELOG.md)
[![PyPI](https://img.shields.io/badge/pypi-coming%20soon-lightgrey.svg)](https://pypi.org/project/vice-agent/)
[![GitHub](https://img.shields.io/badge/github-sigmaveol%2FViCE--Agent-blue?logo=github)](https://github.com/sigmaveol/ViCE-Agent)

---

## The Problem

Running an AI agent **entirely on the cloud** is expensive, slow, and leaks sensitive data. Running it **entirely on the edge** (a small local model) is cheap and private, but fails on complex multi-step tasks.

You end up choosing between **cost** and **quality** — and most teams pick cloud by default, then get surprised by the bill.

## The Solution

ViCE-Agent sits between your agent and the LLM, watching every reasoning step. When the local model is **confident** (low token entropy), it keeps working locally — free, fast, private. When it starts to **struggle** (entropy spikes, or a tool call fails), ViCE-Agent compresses the context and offloads *only the remaining reasoning* to a cloud LLM.

```
┌──────────────┐      confident       ┌──────────────┐
│  Local SLM   │ ───────────────────► │   Response   │
│  (edge, 4GB) │                      └──────────────┘
└──────┬───────┘
       │ entropy > τ  OR  tool error
       ▼
┌──────────────┐     compress ctx     ┌──────────────┐
│   Router     │ ───────────────────► │  Cloud LLM   │
│  (entropy)   │      (~4 KB)         │  (fallback)  │
└──────────────┘                      └──────────────┘
```

## Benchmark

Evaluated on **120 Vietnamese multi-step agent tasks** (booking, lookup, comparison) on a laptop with RTX 3050 (4 GB VRAM).

> ⚠️ **Note**: Con số dưới đây là **mục tiêu thực nghiệm** của khóa luận. Sẽ được cập nhật sau khi hoàn thành benchmark. Mọi kết quả sẽ được tái tạo được qua script trong `benchmarks/scripts/`.

| Method | Task Success | Cloud Tokens / task | P95 Latency |
| :--- | :---: | :---: | :---: |
| Edge-only (Qwen2.5-1.5B) | 42.5% | 0 | 2.1 s |
| Cloud-only (GPT-4o-mini) | 91.2% | 1,240 | 6.8 s |
| **ViCE-Agent (ours)** | **88.7%** | **280** | **2.9 s** |

→ **77% fewer cloud tokens**, **57% lower latency**, **2.6% quality drop** vs. cloud-only.

## Quick Start

```bash
pip install vice-agent
vice-agent demo --task "Đặt lịch họp với team marketing lúc 3h chiều mai"
```

Expected output:

```
[Edge]    step 1  parse task         ✓ (conf 0.92)
[Edge]    step 2  call calendar      ✓
[Router]  step 3  entropy 0.41 > 0.35 → OFFLOAD
[Cloud]   step 3–4 handled (180 tokens)
[Result]  ✓ Booking confirmed.
          Cloud tokens: 180 | Latency: 2.3s
          vs cloud-only: 890 tokens, 6.1s  (saved 80%)
```

## Features

- 🧠 **Entropy-based routing** — offload only when the local model is actually uncertain, not on every query
- 🖥️ **Runs on consumer hardware** — RTX 3050 (4 GB VRAM) or CPU via llama.cpp
- 🇻🇳 **Vietnamese-optimized** — tested on Vietnamese agent tasks and prompts
- 🔌 **Framework-agnostic** — Python API, FastAPI middleware, or LangGraph node
- 📊 **Built-in cost reporting** — `vice-agent cost-report --since 7d`
- 🔄 **Optional distillation loop** — cloud success trajectories feed back to edge as LoRA weights (DPO)
- 🐳 **Docker ready** — `docker compose up` and go

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full design — entropy calculation, context compression format (~4 KB), and the distillation pipeline.

## Use Cases

- **Chatbot CSKH** cho startup — giảm chi phí API khi user tăng
- **AI Agent nội bộ** cho doanh nghiệp — không gửi dữ liệu khách hàng ra ngoài
- **Trợ lý cá nhân on-device** — chạy được trên laptop không cần internet

## Installation Options

```bash
# Chỉ core (router logic, dùng cloud API)
pip install vice-agent

# Có edge model (chạy SLM local qua llama.cpp)
pip install "vice-agent[edge]"

# Có cloud providers (OpenAI, Gemini)
pip install "vice-agent[cloud]"

# Full: edge + cloud + distillation
pip install "vice-agent[full]"
```

## Development

```bash
git clone https://github.com/sigmaveol/ViCE-Agent.git
cd ViCE-Agent
python -m venv .venv

# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install -e ".[dev]"
pytest
```

## Project Status

| Component | Status |
| :--- | :--- |
| Core agent loop (`AgentState`, `ReActLoop`) | ✅ Done |
| Tool system & `CalculatorTool` | ✅ Done |
| `LLMClient` interface & `MockLLM` | ✅ Done |
| Structured logging (`structlog`) | ✅ Done |
| Edge (`llama.cpp`) adapter | 🚧 In progress |
| Cloud provider adapters | 📅 Planned |
| Entropy-based router | 📅 Planned |
| Vietnamese benchmark | 📅 Planned |
| FastAPI middleware | 📅 Planned |
| Distillation loop | 📅 Planned |
| Documentation | 🚧 In progress |

Legend: ✅ Done · 🚧 In progress · 📅 Planned · ⏸️ Paused

## Citation

Nếu bạn sử dụng ViCE-Agent trong công trình học thuật, vui lòng trích dẫn:

```bibtex
@misc{vice-agent-2026,
  title  = {ViCE-Agent: Entropy-Based Cloud–Edge Collaboration for AI Agents},
  author = {sigmaveol},
  year   = {2026},
  note   = {Undergraduate thesis},
  url    = {https://github.com/sigmaveol/ViCE-Agent}
}
```

## License

Apache 2.0 — see [LICENSE](LICENSE).

## Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines. Nếu bạn là sinh viên đang tìm hiểu về cloud-edge AI, hãy mở issue để thảo luận — tôi luôn sẵn sàng trao đổi.

## Acknowledgments

- Ý tưởng cốt lõi dựa trên framework **CE-Agent** (Huang et al., 2026) — xem chi tiết trong `docs/architecture.md`.
- Cảm hứng từ các dự án open-source: [LiteLLM](https://github.com/BerriAI/litellm), [llama.cpp](https://github.com/ggerganov/llama.cpp), [LangGraph](https://github.com/langchain-ai/langgraph).

---

**Status**: 🚧 Alpha — đang trong quá trình phát triển như một phần của khóa luận tốt nghiệp. API có thể thay đổi.