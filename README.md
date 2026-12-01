# AURA AI

### GPU-Accelerated Conversational AI Platform

AURA is a conversational AI platform designed to combine GPU-accelerated speech recognition, local large language models, streaming voice synthesis, and intelligent conversation management.

**Current Version:** v0.4.0

## Implemented Features

- GPU-accelerated speech recognition using Faster Whisper.
- Local LLM inference using Gemma 3 4B and Ollama.
- English, Hindi and Hinglish conversational support.
- Dynamic microphone listening and silence detection.
- Real-time LLM token streaming.
- Sentence-level voice synthesis.
- Concurrent audio synthesis and playback.
- Neural text-to-speech using Edge TTS.
- Consistent voice selection within responses.
- Keyboard-based response interruption.
- Active speech synthesis cancellation.
- Short-term conversational memory.
- Interrupted conversation memory rollback.
- Performance monitoring and latency measurement.
- Graceful shutdown.

## System Architecture

User Voice → Faster Whisper → Gemma 3 → Token Streaming → Sentence Buffer → Neural TTS → Audio Playback

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| GPU Acceleration | NVIDIA CUDA |
| Speech Recognition | Faster Whisper Medium |
| Inference Engine | CTranslate2 |
| Large Language Model | Gemma 3 4B |
| LLM Runtime | Ollama |
| Speech Synthesis | Edge Neural TTS |
| Audio Playback | Pygame |
| Audio Capture | SoundDevice |
| Concurrency | Threading, Asyncio, Queues |
| Version Control | Git and GitHub |

## Performance Benchmarks

Tested on NVIDIA GeForce RTX 4050 Laptop GPU with 6 GB VRAM and 16 GB system RAM.

| Metric | Observed Performance |
|---|---|
| Average speech recognition latency | 1.26 seconds |
| Average first token latency | 2.39 seconds |
| Average LLM generation speed | 40.34 tokens/sec |
| Model warmup time | 2.056 seconds |
| First audio latency | 3.85–8.31 seconds |
| Successful sentence syntheses | 7 |
| Failed sentence syntheses | 0 |

These measurements represent a limited integration test and are not guaranteed performance figures. First audio latency is measured from response generation start, excluding speech recognition and recording.

## Installation

### Prerequisites

- Python 3.11
- Ollama
- Compatible NVIDIA GPU and drivers
- Compatible CUDA and cuDNN runtime libraries
- Microphone and speakers
- Internet connection for Edge TTS

Clone the repository:

```bash
git clone https://github.com/rudranshsonkeshriya/AURA-AI.git
cd AURA-AI
```

Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Download the language model:

```bash
ollama pull gemma3:4b
```

## Running AURA

```powershell
.\.venv\Scripts\python.exe main.py
```

Press SPACE to interrupt an active response.

Say "clear memory" to reset conversation history.

Say "exit" to shut down AURA.

## Project Structure

```text
AURA-AI/
├── core/
│   ├── __init__.py
│   ├── brain.py
│   ├── speech_to_text.py
│   ├── text_to_speech.py
│   ├── streaming_tts.py
│   └── sentence_buffer.py
├── tests/
├── benchmarks/
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Development Roadmap

- [x] GPU-accelerated speech recognition and local LLM integration
- [x] Streaming voice pipeline and keyboard interruption
- [ ] Agentic intelligence and tool calling
- [ ] Model Context Protocol integration
- [ ] Retrieval-Augmented Generation
- [ ] Persistent memory
- [ ] FastAPI backend
- [ ] Interactive frontend dashboard
- [ ] Advanced voice activity detection
- [ ] Automatic voice-based interruption
- [ ] Performance optimization

## Current Limitations

- Neural speech synthesis requires internet connectivity.
- Generated response text is sent to the external TTS service.
- Multilingual speech recognition and response language selection require further refinement.
- Conversation memory is currently session-based.
- Audio synthesis latency varies with network conditions.
- Long responses may be truncated by generation limits.
- Automatic voice-based interruption is not yet implemented.
- Clean-environment installation and broader performance testing remain pending.

## Author

Rudransh Sonkeshriya

B.Tech Computer Science and Engineering

GitHub: https://github.com/rudranshsonkeshriya

## Project Status

Actively under development — v0.4.0.

AURA aims to evolve into a GPU-accelerated conversational AI platform with agentic intelligence, MCP integration, knowledge retrieval and intelligent task execution.

## Version 0.6.0 — Agentic Intelligence, MCP, RAG and Persistent Memory

### Agentic Intelligence
- Structured LLM-based intent routing.
- Dynamic tool registry with 10 registered tools.
- Pydantic-based argument validation.
- Confirmation-gated sensitive operations.
- Tool execution and latency monitoring.

### Model Context Protocol (MCP)
- Custom MCP filesystem server.
- Dynamic tool discovery.
- Restricted workspace access.
- File listing and reading.
- Workspace permission monitoring.
- File creation gated behind confirmation.

### Retrieval-Augmented Generation (RAG)
- Local document indexing using SQLite FTS5.
- BM25-based lexical retrieval.
- Document chunking and overlapping context.
- Source-grounded response generation.
- Dynamic knowledge base refresh.
- TXT and Markdown document support.

### Persistent Memory
- SQLite-based conversation storage.
- Automatic memory restoration on startup.
- Recent conversation context for LLM inference.
- Timestamped conversation records.
- Interrupted response exclusion.
- Voice-controlled memory statistics and deletion.

### Current Architecture
User Voice
    -> GPU-Accelerated Whisper
    -> Intelligent Agent Router
    -> Native Tools / MCP / RAG / Conversation Memory
    -> Gemma 3:4B
    -> Streaming Neural TTS
    -> Persistent Conversation Storage

### Current Limitations
- Conversation context is limited to five recent exchanges.
- Persistent memory is stored locally without encryption.
- RAG currently uses lexical rather than vector retrieval.
- Tool routing is LLM-based and may occasionally misclassify requests.
- Interactive approval for file creation is not yet implemented.
- Edge Neural TTS requires internet connectivity.
- Response interruption currently uses a keyboard hotkey.

### Upcoming Features
- FastAPI backend and REST APIs.
- Interactive web dashboard.
- Live conversation interface.
- Hardware monitoring dashboard.
- Custom-trained ML intent classifier.
- Model evaluation and inference optimization.
