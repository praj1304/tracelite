import time

from sdk.tracelite import RagTrace, trace


@trace("simple-call", model="gpt-4o-mini", prompt_version="v1")
def ask(question: str) -> str:
    time.sleep(0.2)  # pretend this is an LLM call
    return "fake answer to: " + question


def answer_with_rag(question: str):
    t = RagTrace("rag-answer", prompt_version="v2")
    with t.step("retrieval", input=question) as s:
        time.sleep(0.1)  # pretend this is a vector search
        s["output"] = "doc1 | doc2 | doc3"
    with t.step("llm", model="gpt-4o-mini", input=question) as s:
        time.sleep(0.3)  # pretend this is the LLM call
        s["output"] = "answer to '" + question + "' based on the 3 documents"
    return t.send()


if __name__ == "__main__":
    for i in range(5):
        ask("question " + str(i))
    for i in range(5):
        answer_with_rag("how do I reset my password " + str(i))
    print("sent 10 traces, check http://localhost:8000/metrics")
