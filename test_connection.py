"""Explicit live API smoke test (may incur token charges)."""
from michael_kearns_capstone.config import get_model
from michael_kearns_capstone.workflow import message_text


def main():
    try:
        response = get_model().invoke("Explain an AI agent in one short sentence.")
        print(message_text(response))
        print("Usage:", response.usage_metadata)
    except Exception as exc:
        print(f"Connection failed ({type(exc).__name__}). Check .env, model access, billing and network.")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
