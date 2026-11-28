

# AURA AI



### GPU-Accelerated Conversational AI Platform with Agentic Intelligence and MCP Integration



![Python](https://img.shields.io/badge/Python-3.11-blue)

![CUDA](https://img.shields.io/badge/NVIDIA-CUDA-76B900)

![Ollama](https://img.shields.io/badge/LLM-Ollama-black)

![Version](https://img.shields.io/badge/Version-0.3.0-blue)

![Status](https://img.shields.io/badge/Status-In%20Development-orange)



## Overview



AURA AI is a GPU-accelerated conversational AI platform designed to enable natural human-computer interaction through voice, multilingual speech recognition, local large language models, and intelligent agent-based automation.



The project aims to integrate real-time conversational intelligence, contextual memory, Retrieval-Augmented Generation (RAG), and Model Context Protocol (MCP) into a unified AI assistant.



AURA prioritizes local AI inference, privacy, modular architecture, and hardware-accelerated performance.



> This project is currently under active development.



## Key Features



### Currently Implemented



- GPU-accelerated speech recognition using Faster Whisper.

- Automatic speech detection and dynamic recording.

- Configurable silence detection.

- Automatic language identification.

- Experimental English, Hindi, and Hinglish recognition.

- Local LLM inference through Ollama.

- Context-aware conversational memory.

- Text-to-speech response generation.

- NVIDIA CUDA acceleration.

- CPU fallback for speech recognition.

- Speech inference latency monitoring.

- LLM token generation speed monitoring.

- Modular Python architecture.



### Upcoming Features



- Real-time streaming speech recognition.

- Voice interruption and barge-in support.

- Agentic AI and intelligent tool execution.

- Model Context Protocol (MCP) integration.

- Retrieval-Augmented Generation (RAG).

- Persistent conversational memory.

- Multilingual neural text-to-speech.

- FastAPI backend.

- Interactive web dashboard.

- GPU performance benchmarking.

- Document processing and knowledge retrieval.



## System Architecture



```mermaid

flowchart TD

&#x20;   A[User Voice Input] --> B[Dynamic Audio Capture]

&#x20;   B --> C[Voice Activity Detection]

&#x20;   C --> D[Faster Whisper STT]

&#x20;   D --> E[Conversational AI Brain]

&#x20;   F[Conversation Memory] <--> E

&#x20;   E --> G[Ollama Local LLM]

&#x20;   G --> H[Response Generation]

&#x20;   H --> I[Text to Speech]

&#x20;   I --> J[Audio Output]

```



## Technology Stack



| Component | Technology |

|---|---|

| Programming Language | Python 3.11 |

| Speech Recognition | Faster Whisper |

| AI Inference Engine | CTranslate2 |

| GPU Acceleration | NVIDIA CUDA |

| Large Language Model | Qwen 2.5 3B |

| LLM Runtime | Ollama |

| Audio Processing | SoundDevice, NumPy, SciPy |

| Text-to-Speech | pyttsx3 |

| Backend - Planned | FastAPI |

| Agent Integration - Planned | MCP |

| Version Control | Git and GitHub |

| Development Environment | PyCharm |



## Project Structure



```text

AURA-AI/

|

|-- core/

|   |-- __init__.py

|   |-- brain.py

|   |-- speech_to_text.py

|   |-- text_to_speech.py

|

|-- main.py

|-- test_mic.py

|-- requirements.txt

|-- .gitignore

|-- README.md

```



## Hardware Environment



The project is being developed and tested on:



- NVIDIA GeForce RTX 4050 Laptop GPU

- 6 GB dedicated GPU memory

- AMD Ryzen 7 processor

- 16 GB RAM

- Windows 11

- Python 3.11



## Installation



### 1. Clone the repository



```bash

git clone https://github.com/rudranshsonkeshriya/AURA-AI.git

cd AURA-AI

```



### 2. Create a virtual environment



```powershell

py -3.11 -m venv .venv

```



### 3. Install dependencies



```powershell

.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

```



### 4. Install Ollama



Download Ollama from:



https://ollama.com/download



### 5. Download the language model



```bash

ollama pull qwen2.5:3b

```



### 6. Launch AURA



```powershell

.\\.venv\\Scripts\\python.exe main.py

```



Whisper model files are downloaded automatically during the first initialization.



GPU inference requires compatible NVIDIA drivers and CUDA/cuDNN runtime libraries.



## Voice Commands



| Command | Function |

|---|---|

| Clear memory | Clears conversation history |

| Stop AURA | Terminates the assistant |

| Goodbye | Ends the conversation |

| Exit | Shuts down the application |



## Performance Monitoring



AURA currently monitors:



- Speech recognition latency

- Recording duration

- Real-time factor

- Language detection confidence

- LLM response generation latency

- Token generation speed

- Conversation history size



Formal performance benchmarks will be published after model optimization and controlled testing.



## Development Roadmap



- [x] Project initialization

- [x] Python virtual environment

- [x] Text-to-speech engine

- [x] GPU-accelerated speech recognition

- [x] Local LLM integration

- [x] Conversational memory

- [x] Dynamic listening engine

- [x] Performance monitoring

- [ ] Multilingual model optimization

- [ ] Streaming audio pipeline

- [ ] Voice interruption handling

- [ ] Agentic intelligence

- [ ] MCP server integration

- [ ] Retrieval-Augmented Generation

- [ ] Persistent memory

- [ ] FastAPI backend

- [ ] Interactive frontend

- [ ] Comprehensive benchmarking

- [ ] Stable release



## Current Limitations



- Hindi and Hinglish transcription accuracy requires further optimization.

- Speech detection currently uses an amplitude-based approach.

- Speech recognition is performed after recording rather than through continuous streaming.

- Conversation memory is temporary and session-based.

- Text-to-speech quality depends on installed system voices.

- GPU memory limitations may affect larger AI models.

- Agentic AI, MCP, and RAG integration are planned but not yet implemented.



## Project Objectives



AURA aims to explore practical applications of:



- Generative AI

- Agentic AI

- Natural Language Processing

- GPU-accelerated computing

- Large Language Models

- Conversational AI

- Model Context Protocol

- AI systems engineering



## Author



**Rudransh Sonkeshriya**



B.Tech - Computer Science and Engineering



GitHub: https://github.com/rudranshsonkeshriya



## Project Status



**Version 0.3.0 | Active Development**



AURA is being developed incrementally as a modular AI platform, with a focus on intelligent automation, local inference, and efficient conversational interaction.




