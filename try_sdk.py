import time
from sdk.tracelite import trace


@trace("fake-llm", model="gpt-4o-mini", prompt_version="v1")
def ask(question: str) -> str:
    time.sleep(0.3)  # pretend this is an LLM call
    return "answer to: " + question


if __name__ == "__main__":
    for i in range(10):
        ask("question " + str(i))
    print("Sent 10 traced calls.")
