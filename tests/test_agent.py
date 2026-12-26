import json
from collections import Counter
from app.agents.ndr_agent import NDRAgent

DATASET = "/home/dhivya/dellivery-data/sample_conversations.jsonl"

agent = NDRAgent()
correct = 0
total = 0
results = Counter()

with open(DATASET, "r", encoding="utf-8") as file:
    for line in file:
        data = json.loads(line)
        message = " ".join(data.get("customer_turns", []))

        predicted = agent.process_message(
            data["conversation_id"], "", message
        )

        actual = data["gold"]["action"]
        predicted_action = predicted["action"]

        total += 1
        if predicted_action == actual:
            correct += 1

        results[(actual, predicted_action)] += 1

print("\n===== AGENT EVALUATION =====")
print("Total conversations:", total)
print("Correct predictions:", correct)
print("Accuracy:", round(correct / total * 100, 2), "%")

print("\n===== ACTION RESULTS =====")
for (actual, predicted), count in sorted(results.items()):
    print(f"Expected: {actual:15} Predicted: {predicted:15} Count: {count}")
