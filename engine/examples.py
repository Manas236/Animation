"""Generate verifiable worked examples from the job seed."""
from decimal import Decimal


def personalize(item, rng):
    sentences = list(item["sentences"])
    details = {}
    if item["action"] == "growth":
        principal = rng.choice([100, 200, 400, 500])
        rate = rng.choice([5, 10, 15, 20])
        step = 1 + Decimal(rate) / 100
        balances = [Decimal(principal) * step**year for year in range(7)]
        sentences[1] = f"Imagine depositing {principal} units at a fixed annual rate of {rate} percent."
        sentences[2] = f"One year later, the balance reaches {balances[1]:.0f} units."
        sentences[3] = f"In year two, the same rate applies to all {balances[1]:.0f} units."
        details["values"] = [float(v) for v in balances]
    elif item["action"] == "spread":
        count = rng.choice([9, 16, 25])
        sentences[1] = f"Follow the same {count} molecules as liquid water begins to freeze."
        details["count"] = count
    elif item["action"] == "flow" and "DNS" in item["topic"]:
        host = rng.choice(["example.org", "example.net", "example.com"])
        sentences[0] = f"What happens when you type {host} into a browser?"
    elif item["action"] == "orbit":
        sentences[0] = rng.choice(["Why does an orbiting satellite keep missing the ground?", "What bends a moving satellite into an orbit?"])
    elif item["action"] == "flow":
        sentences[0] = rng.choice(["How can mail keep moving after a horse tires?", "How could riders move a message across a long trail?"])
    return sentences, details
