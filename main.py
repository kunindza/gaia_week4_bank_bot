import json
from agent import run_quote_agent

def main():
    tests = [
        "SEPA transfer of 1200 EUR, plan standard",
        "Local transfer 500 GEL premium",
        "International transfer 2000 USD standard",
        "How much will it cost to transfer money?"
    ]
    for t in tests:
        print("\nUSER:", t)
        q = run_quote_agent(t)
        print(json.dumps(q.model_dump(), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()