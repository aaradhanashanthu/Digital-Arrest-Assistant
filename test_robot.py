# Runs every test message through the robot and saves the results in a table.
import csv

# Load only the "brain" part of app.py (not the web page part)
code = open("app.py", encoding="utf-8").read()
brain_code = code.split("# ---------------- The web page")[0]
exec(brain_code)

facts = load_facts("data/fact_sheet.txt")

rows = []
with open("tests/test_messages.txt", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line == "" or "|" not in line:
            continue
        group, message = [part.strip() for part in line.split("|", 1)]
        results = find_answer(message, facts)
        answer = ", ".join(fact["id"] for fact in results) or "I don't know"
        rows.append([len(rows) + 1, group, message, answer, ""])
        print(f"{len(rows)}. [{group}] {message[:60]}...  ->  {answer}")

with open("tests/test_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["No", "Group", "Message", "Robot answer (fact IDs)", "Mark"])
    writer.writerows(rows)

print("\nSaved to tests/test_results.csv")