"""Terminal chat: python -m src.chat --email <requester email> [--conversation <id>]"""

import argparse
import uuid

from src.graph import run_turn


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the support agent in the terminal.")
    parser.add_argument("--email", required=True, help="requester email (identity comes from accounts.csv)")
    parser.add_argument("--conversation", default=None, help="conversation id to continue")
    args = parser.parse_args()
    conversation_id = args.conversation or f"cli-{uuid.uuid4().hex[:8]}"
    print(f"conversation {conversation_id} (empty line or Ctrl-D to quit)")
    while True:
        try:
            message = input("you> ").strip()
        except EOFError:
            break
        if not message:
            break
        r = run_turn(conversation_id, args.email, message)
        print(f"agent [{r.action}]> {r.reply}")
        if r.citations:
            print(f"  sources: {', '.join(r.citations)}")
        if r.errors:
            print(f"  errors: {', '.join(r.errors)}")


if __name__ == "__main__":
    main()
