# Flask GPT Chat

Simple Flask + Jinja chat UI that forwards prompts to the OpenAI ChatCompletion API and stores per-session histories in files.

Setup

1. Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Set your OpenAI API key:

```bash
export OPENAI_API_KEY="sk-..."
```

Run

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser. Histories are saved per session in the `histories/` directory as JSON files.

Notes

- Do not commit your API key. Use environment variables.
- You can change the model in `app.py`.
