# The Clean Code Bot (Automated Refactorer)

CLI tool that receives a dirty/undocumented source file and generates a refactored version aligned with SOLID principles, including technical documentation (Docstrings/JSDoc).

## Features

- Python CLI with `click`
- Two-step prompt strategy (CoT-inspired):
  1. Structured code analysis
  2. Refactoring based on analysis
- Prompt-injection hardening:
  - Input size validation
  - Control-character sanitization
  - Neutralization of suspicious instruction patterns
- Multi-provider LLM support:
  - OpenAI
  - Groq (OpenAI-compatible endpoint)

## Project Structure

```
clean_code_bot/
  __init__.py
  __main__.py
  cli.py
  llm_client.py
  prompts.py
  refactor_service.py
  security.py
examples/
  before_dirty.py
  after_clean.py
requirements.txt
```

## Setup

```bash
python3 -m virtualenv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If `virtualenv` is not installed yet:

```bash
python3 -m pip install --user virtualenv
```

### Environment Variables

Choose one provider.

Recommended approach (project-local `.env`):

```bash
cp .env.example .env
```

#### OpenAI

```bash
export OPENAI_API_KEY="your_key"
export OPENAI_MODEL="gpt-4o-mini"   # optional
```

#### Groq

```bash
export GROQ_API_KEY="your_key"
export GROQ_MODEL="llama-3.3-70b-versatile"   # optional
```

### How to get a Groq API key (Free Tier)

1. Go to the Groq Console: `https://console.groq.com`
2. Create an account (free) or sign in.
3. Open the API Keys section.
4. Create a new key and copy it.
5. Set it in your local environment:

```bash
cp .env.example .env
```

Edit `.env` and set:

```bash
CLEAN_CODE_BOT_PROVIDER=groq
GROQ_API_KEY="your_key_here"
GROQ_MODEL="llama-3.3-70b-versatile"
```

Then run:

```bash
source .venv/bin/activate
python -m clean_code_bot examples/before_dirty.py
```

You can also set:

```bash
export CLEAN_CODE_BOT_PROVIDER="openai"  # or "groq"
```

## Testing Without an API Key

You can validate core behavior without `OPENAI_API_KEY` or `GROQ_API_KEY`.

What is covered offline:

- CLI availability and help output.
- Clear error handling when API key is missing.
- Prompt-injection sanitization and input-size validation.

Install test dependencies:

```bash
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Run tests:

```bash
pytest -q
```

## Usage

```bash
python -m clean_code_bot path/to/dirty_file.py
```

This generates `dirty_file.clean.py` in the same folder.

Optional flags:

```bash
python -m clean_code_bot path/to/file.py \
  --output path/to/file.refactored.py \
  --provider groq \
  --model llama-3.3-70b-versatile \
  --save-analysis analysis.txt
```

## Security Notes

- Input code is treated as untrusted data.
- Suspicious prompt-injection patterns are neutralized before prompt assembly.
- No command execution is performed from input content.
