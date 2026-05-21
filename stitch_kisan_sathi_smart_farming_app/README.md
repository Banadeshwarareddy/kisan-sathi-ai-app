# Kisan Sathi Smart Farming App

## Local AI Chatbot (Ollama + Llama)

The chatbot now runs fully locally with Ollama.

### Setup

1. Install Ollama from [https://ollama.com/download](https://ollama.com/download)
2. Start Ollama:
   - `ollama serve`
3. Pull a model:
   - `ollama pull llama3.2`
4. Start Django:
   - `python manage.py runserver`

### Troubleshooting

- `Ollama not running`
  - Run: `ollama serve`
- `Model not found`
  - Run: `ollama pull llama3.2`
- `Out of memory`
  - Use smaller model: `ollama pull gemma2:2b`
  - Set in `.env`: `OLLAMA_MODEL=gemma2:2b`
- `Slow responses`
  - Use faster model: `ollama pull llama3.2`
- `Port 11434 in use`
  - Set in `.env`: `OLLAMA_HOST=http://localhost:11435`
  - Run: `ollama serve --port 11435`

### RAM guidance

- 4GB RAM: `llama3.2`
- 8GB RAM: `llama3.2:3b` or `mistral`
- 16GB RAM: `llama3.1:8b`
