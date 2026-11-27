"""Fill TraceLite with demo data: two prompt versions and a few slow spikes.

Run the API first, then: python seed.py
"""

import os
import random

import httpx

BASE = os.getenv("TRACELITE_API", "http://localhost:8000")
random.seed(7)

QUESTIONS = {
    "What is the refund policy?": "The refund policy gives a full refund within 30 days of purchase.",
    "How do I reset my password?": "To reset your password, open settings and choose reset password.",
    "Which plans include API access?": "The Pro and Team plans include API access.",
    "How long does shipping take?": "Shipping takes 3 to 5 working days inside India.",
    "Can I change my billing date?": "You can change your billing date once per month on the billing page.",
}


def make_trace(version: str, spike: bool = False):
    question = random.choice(list(QUESTIONS))
    if version == "v1":
        # older prompt: slower, longer, vague answers
        latency = max(100, random.gauss(900, 120))
        prompt_tokens = random.randint(700, 900)
        completion_tokens = random.randint(60, 100)
        answer = "Please check our website for details."
    else:
        latency = max(100, random.gauss(650, 90))
        prompt_tokens = random.randint(400, 600)
        completion_tokens = random.randint(40, 80)
        answer = QUESTIONS[question]

    if spike:  # simulate a bad call
        latency *= 8
        prompt_tokens *= 5

    spans = [
        {
            "kind": "retrieval",
            "input": question,
            "output": "doc1 | doc2 | doc3",
            "latency_ms": max(20, random.gauss(120, 20)),
        },
        {
            "kind": "llm",
            "model": "gpt-4o-mini",
            "input": question,
            "output": answer,
            "latency_ms": latency,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
        },
    ]
    body = {"name": "support-bot", "prompt_version": version, "spans": spans}
    r = httpx.post(BASE + "/traces", json=body, timeout=10)
    r.raise_for_status()


if __name__ == "__main__":
    for _ in range(30):
        make_trace("v1")
    for _ in range(30):
        make_trace("v2")
    for _ in range(3):
        make_trace("v2", spike=True)
    print("seeded 63 traces")
