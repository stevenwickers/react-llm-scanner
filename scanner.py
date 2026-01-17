from pathlib import Path
from typing import List, Optional
from openai import OpenAI
from config import get_model

IGNORE_DIRS = {"node_modules", "dist", "build", ".git", ".next"}
EXTS = {".js", ".jsx", ".ts", ".tsx"}

SYSTEM_PROMPT = (
    "You are a secure code reviewer specializing in React and TypeScript. "
    "Only report real vulnerabilities or clearly risky patterns."
)

USER_PROMPT = """
Analyze the following React file for security vulnerabilities.

Focus on:
- XSS (dangerouslySetInnerHTML, innerHTML)
- Injection (eval, new Function)
- Auth mistakes (client-side-only checks)
- Insecure redirects (window.location)
- Secrets in source code

Return a short bullet list with:
severity, issue, why it matters, and how to fix.

File: {path}
Code:
{code}
"""

def iter_react_files(src_dir: Path) -> List[Path]:
    files = []
    for p in src_dir.rglob("*"):
        if p.is_dir():
            continue
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if p.suffix.lower() in EXTS:
            files.append(p)
    return files

def scan_react_src(
    src_dir: Path,
    max_files: int = 25,
    api_key: Optional[str] = None,
):
    client = OpenAI(api_key=api_key) if api_key else OpenAI()
    model = get_model()

    files = iter_react_files(src_dir)[:max_files]

    for idx, path in enumerate(files, start=1):
        try:
            code = path.read_text(errors="ignore")

            response = client.responses.create(
                model=model,
                input=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": USER_PROMPT.format(
                            path=str(path),
                            code=code[:12_000],
                        ),
                    },
                ],
                temperature=0,
            )

            output = (response.output_text or "").strip()
            if output and "no issues" not in output.lower():
                print("\n" + "=" * 80)
                print(f"[{idx}] {path}")
                print(output)

        except Exception as e:
            print(f"ERROR scanning {path}: {e}")
