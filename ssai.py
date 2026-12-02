#!/usr/bin/env python3
"""SS-AI-Terminal: local GGUF assistant and guarded Linux command runner."""
import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

SYSTEM_PROMPT = """You are SS-AI-Terminal, an offline Linux command-line assistant.
Be concise and technically careful. Explain commands before recommending them.
Never claim a command was executed unless the user executed it.
Prefer safe, non-destructive commands. Warn clearly about data loss, privilege changes,
network downloads, and commands that modify system files.
When asked for a command, provide the command in a fenced code block and explain it.
"""

class Assistant:
    def __init__(self, model_path: str, threads: int, ctx: int):
        try:
            from llama_cpp import Llama
        except ImportError as exc:
            raise SystemExit(
                "Missing dependency. Activate your venv and run: pip install -r requirements.txt"
            ) from exc
        if not Path(model_path).is_file():
            raise SystemExit(f"Model file not found: {model_path}")
        print("Loading local model; first startup may take a while...")
        self.llm = Llama(
            model_path=model_path,
            n_threads=threads,
            n_ctx=ctx,
            verbose=False,
        )
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def ask(self, prompt: str) -> str:
        self.history.append({"role": "user", "content": prompt})
        # Keep a bounded conversation so it fits smaller local models.
        messages = self.history[-11:]
        result = self.llm.create_chat_completion(
            messages=messages,
            temperature=0.55,
            max_tokens=700,
        )
        answer = result["choices"][0]["message"]["content"].strip()
        self.history.append({"role": "assistant", "content": answer})
        return answer

def run_command(command: str):
    if not command.strip():
        return
    print("\nCommand to execute:")
    print("  " + command)
    print("This runs with your current user permissions.")
    confirm = input("Execute? [y/N] ").strip().lower()
    if confirm != "y":
        print("Cancelled.")
        return
    try:
        # Run in the user's shell so ordinary pipes/redirection work.
        subprocess.run(command, shell=True, check=False)
    except KeyboardInterrupt:
        print("\nInterrupted.")

def main():
    parser = argparse.ArgumentParser(description="Offline AI terminal")
    parser.add_argument("--model", required=True, help="Path to a local GGUF model")
    parser.add_argument("--threads", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--ctx", type=int, default=4096)
    args = parser.parse_args()

    assistant = Assistant(args.model, args.threads, args.ctx)
    print("\nSS-AI-Terminal | offline local AI")
    print("Commands: /help, /run <command>, /clear, /exit")
    print("AI replies are suggestions; nothing is executed automatically.\n")

    while True:
        try:
            line = input("ssai> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if not line:
            continue
        if line in ("/exit", "/quit"):
            break
        if line == "/help":
            print("Ask a question normally. /run <command> executes a reviewed shell command.")
            print("/clear clears the AI conversation. /exit closes the terminal.")
            continue
        if line == "/clear":
            assistant.history = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("Conversation cleared.")
            continue
        if line.startswith("/run "):
            run_command(line[5:])
            continue
        try:
            print("\n" + assistant.ask(line) + "\n")
        except Exception as exc:
            print(f"Local AI error: {exc}", file=sys.stderr)

if __name__ == "__main__":
    main()
