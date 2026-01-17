import os

def get_model() -> str:
    return os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
