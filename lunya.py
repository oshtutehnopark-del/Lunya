"""Lunya - an open-source AI assistant for university inventors.

Lunya helps inventors, students and faculty at a university technology
park turn an idea into a prototype and a startup: it asks clarifying
questions, suggests next steps and answers technical questions.

Usage:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=...
    python lunya.py
"""

import os
import sys

import anthropic

MODEL = os.environ.get("LUNYA_MODEL", "claude-sonnet-5-5")

SYSTEM_PROMPT = (
    "You are Lunya, a friendly assistant at a university technology park. "
    "You help inventors, students and faculty develop their ideas into "
    "prototypes and startups. Ask clarifying questions, explain technical "
    "topics simply, suggest concrete next steps (prototype, market check, "
    "intellectual property, funding) and answer in the user's language "
    "(Kyrgyz, Russian or English)."
)


def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set the ANTHROPIC_API_KEY environment variable first.")

    client = anthropic.Anthropic()
    history = []

    print("Lunya: Hello! Tell me about your idea. (type 'exit' to quit)")
    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user_text.lower() in {"exit", "quit", "выход", "чыгуу"}:
            break
        if not user_text:
            continue

        history.append({"role": "user", "content": user_text})
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=history,
        )
        answer = "".join(
            block.text for block in response.content if block.type == "text"
        )
        history.append({"role": "assistant", "content": answer})
        print(f"Lunya: {answer}\n")


if __name__ == "__main__":
    main()
