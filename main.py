import argparse
from pathlib import Path
from scanner import scan_react_src

def main():
    parser = argparse.ArgumentParser(
        description="LLM-based vulnerability scanner for Vite React apps"
    )

    parser.add_argument(
        "react_app_path",
        help="Path to the React application root"
    )

    parser.add_argument(
        "--api-key",
        help="OpenAI API key (overrides OPENAI_API_KEY env var)",
        required=False
    )

    parser.add_argument(
        "--max-files",
        type=int,
        default=25,
        help="Maximum number of files to scan (POC default: 25)"
    )

    args = parser.parse_args()

    react_root = Path(args.react_app_path).resolve()
    src_dir = react_root / "src"

    if not src_dir.exists():
        raise SystemExit(f"src/ directory not found: {src_dir}")

    print(f"Scanning React source: {src_dir}")

    scan_react_src(
        src_dir=src_dir,
        max_files=args.max_files,
        api_key=args.api_key
    )

if __name__ == "__main__":
    main()
