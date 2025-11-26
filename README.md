# Product Description Generator (Flask + Ollama)

This Flask app generates product descriptions using **Ollama** - a local LLM server. It accepts a product name, keywords, and tone selection.

## Prerequisites

1. **Install Ollama**: Download from https://ollama.com
2. **Pull a model**: Open terminal and run:
   ```powershell
   ollama pull llama3.2
   ```
   Or try: `phi4`, `ministral`, `qwen2.5`, etc.

3. **Start Ollama** (it usually auto-starts, but you can run):
   ```powershell
   ollama serve
   ```

## Quick Start (Windows PowerShell)

1. Create and activate a virtual environment

```powershell
python -m venv .venv --without-pip
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Run the app

```powershell
python app.py
```

4. Open in browser

Navigate to http://127.0.0.1:5000

## Features

- ✅ Product name and keyword input
- ✅ Tone selection (Neutral, Friendly, Luxury, Energetic)
- ✅ Mode toggle: Template (recommended) or Ollama (local LLM)
- ✅ Template mode: deterministic, tone-aware descriptions
- ✅ Ollama mode: calls local LLM at http://localhost:11434 (optional)

## Configuration

Change the model by setting environment variable:
```powershell
$env:OLLAMA_MODEL = "phi4"
python app.py
```

Or edit `generator.py` line 14 to change default model.

## Troubleshooting

- **Template vs Ollama quality**: If Ollama generates meta-instructions instead of descriptions, switch to Template mode.
- **Ollama not running**: Switch mode to Template, or run `ollama serve` and `ollama pull llama3.2`.
- **First run is slow (Ollama)**: Model may download (~2GB). Template mode has no delay.

## Submission Summary

- Objective: Build a Flask app that generates product descriptions from product name, keywords, and tone.
- Implementation: Default Template generator (reliable). Optional Ollama integration with toggle.
- Stretch goal: Tone selection implemented.
- Notes: We tested transformers (GPT-2) and Ollama prompts, but for consistent, high-quality classroom demos, Template mode is recommended.
