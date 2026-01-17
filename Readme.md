# Vite React LLM Vulnerability Scanner (POC)

This project is a **proof of concept (POC)** Python CLI tool that uses an **LLM (OpenAI / ChatGPT via the OpenAI API)** to scan a **Vite React application** for potential security vulnerabilities.

The scanner:
- Walks the React `src/` directory (by default)
- Sends source files to an LLM for review
- Outputs results to the console and/or a structured `report.json`

> ⚠️ This is **not** a replacement for a full SAST tool (Semgrep, CodeQL, etc.).  
> It is an **AI-assisted reviewer** intended for experimentation and learning.

---

## Features

- Scans Vite React source files (`.js`, `.jsx`, `.ts`, `.tsx`)
- Detects common frontend security issues:
  - XSS (e.g., `dangerouslySetInnerHTML`, `innerHTML`)
  - Injection patterns (`eval`, `new Function`)
  - Client-side auth mistakes
  - Insecure redirects
  - Secrets accidentally committed to source
- Supports configuration via:
  - CLI flags
  - environment variables
  - optional `.env` file
- Outputs:
  - Console findings (human readable)
  - JSON report (machine readable)

---

## Project Structure

```
vite-llm-scanner/
├── main.py        # CLI entry point
├── scanner.py     # React scanning logic
├── config.py      # OpenAI configuration (env/.env + model)
├── .env           # (optional) API key + model
├── .env.example   # example env file
└── README.md
```

---

## Requirements

- Python **3.10+**
- An **OpenAI API key**
- A local **Vite React app**

---

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install openai python-dotenv
```

---

## Environment Configuration

### `.env` (recommended for local dev)

Create a `.env` file in the scanner project root:

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4.1-mini
```

- `OPENAI_MODEL` is optional (defaults to `gpt-4.1-mini`).

### `.env.example`

Create a file named `.env.example` (or copy/paste this):

```env
# Copy this file to .env and fill in your values

OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4.1-mini
```

> The `.env` file is loaded automatically at runtime using `python-dotenv`.

---

## Usage

### Basic scan (scans `<react-app>/src`)

```bash
python main.py /path/to/vite-react-app
```

Example:

```bash
python main.py ~/projects/interview-ui
```

---

## Command-Line Arguments

| Argument | Description |
|---|---|
| `react_app_path` | **Required.** Path to the React app root (the folder containing `src/`) |
| `--api-key` | Optional OpenAI API key (overrides `OPENAI_API_KEY`) |
| `--model` | Optional model name (overrides `OPENAI_MODEL`) |
| `--max-files` | Max number of files to scan (default: `25`) |
| `--json` | If set, write a JSON report file |
| `--out` | JSON report output path (default: `report.json`) |

### Scan with API key passed via CLI (POC only)

```bash
python main.py /path/to/vite-react-app --api-key sk-xxxxxxxx
```

> ⚠️ Passing API keys via CLI may store them in shell history or expose them via process lists.  
> Prefer `.env` or environment variables for anything beyond a POC.

### Limit number of scanned files

```bash
python main.py /path/to/vite-react-app --max-files 25
```

(Default is `25` to keep cost/runtime low.)

---

## JSON Output

Enable JSON output:

```bash
python main.py /path/to/vite-react-app --json
```

Or specify a file name:

```bash
python main.py /path/to/vite-react-app --json --out my_report.json
```

### Example `report.json` format

```json
{
  "tool": "vite-llm-scanner",
  "repo_root": "/path/to/vite-react-app",
  "scanned_dir": "/path/to/vite-react-app/src",
  "model": "gpt-4.1-mini",
  "generated_at": 1737132800,
  "summary": {
    "total": 3,
    "by_severity": { "critical": 0, "high": 1, "medium": 2, "low": 0, "info": 0 }
  },
  "findings": [
    {
      "file": "src/components/Profile.tsx",
      "severity": "medium",
      "confidence": "high",
      "title": "Potential XSS via dangerouslySetInnerHTML",
      "why": "Untrusted HTML may be rendered without sanitization.",
      "how_to_fix": "Sanitize HTML input or avoid dangerouslySetInnerHTML.",
      "evidence": "dangerouslySetInnerHTML={{ __html: userContent }}",
      "start_line": 120,
      "end_line": 126
    }
  ],
  "errors": []
}
```

---

## Architecture Overview

High-level flow of the scanner:

```
User CLI
  |
  v
main.py
  |
  |-- resolves React app path
  |-- validates src/ directory
  |-- passes src_dir + CLI options
  v
scanner.py
  |
  |-- finds React source files
  |-- sends file content to LLM
  |-- parses results
  |-- prints and/or writes JSON
  v
OpenAI Responses API
  |
  v
LLM Security Analysis
  |
  v
Console Output + report.json
```

### Design Notes

- `main.py` controls runtime inputs and CLI arguments
- `scanner.py` contains scanning logic only
- `config.py` isolates configuration and secrets
- This separation mirrors real-world Python security tooling

---

## Security Notes

- Passing API keys via CLI is supported for POC purposes only.
- CLI keys may appear in shell history or process lists.
- For real usage, prefer:
  - `.env` files
  - Environment variables
  - Secrets managers (Vault, AWS/GCP/Azure)

---

## Why This Project Exists

This project was built to explore:
- Using LLMs for static-style code review
- Improving vulnerability detection coverage with AI
- Understanding tradeoffs between precision and recall
- Applying Python as an orchestration layer for security tooling

It intentionally favors clarity over completeness.

---

## Planned Enhancements (Optional)

- Chunk large files (instead of truncation)
- Keyword pre-filtering to reduce cost/noise
- Deduplicate findings
- SARIF output (GitHub code scanning)
- CI integration (fail build on high/critical)
