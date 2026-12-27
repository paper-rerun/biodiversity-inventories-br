"""Repeated records. check FILE | compare DOC | inputs | assemble. Rules in REPEATS.md"""
import csv, json, os, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "qa", "repeats")
KINDS = {"same", "pooled", "split", "other_measure"}
HIDDEN_COLUMNS = {"origin", "decision_ids", "bibliographicCitation", "license", "doc_id", "count_role", "repeats_occurrenceID", "repeat_kind", "repeat_note"}


def ReadRows(path):
	return list(csv.DictReader(open(path, encoding="utf-8", newline="")))


def DocumentRows(doc_id):
	return {row["occurrenceID"]: row for row in ReadRows(os.path.join(FOLDER, "input", doc_id + "_occurrences.csv"))}


def Problems(marks, rows):
	# Everything the rules let a script refuse
	problems = []
	repeats = {}
	for item in marks["repeats"]:
		occurrence_id = item["occurrenceID"]
		if occurrence_id in repeats:
			problems.append(f"{occurrence_id} listed twice")
		repeats[occurrence_id] = item
	for occurrence_id, item in repeats.items():
		if occurrence_id not in rows:
			problems.append(f"{occurrence_id} is not a row")
			continue
		if item["kind"] not in KINDS:
			problems.append(f"{occurrence_id} kind {item['kind']}")
		if not item["repeats"] or len(set(item["repeats"])) != len(item["repeats"]):
			problems.append(f"{occurrence_id} has no link, or a link twice")
		for target in item["repeats"]:
			if target not in rows:
				problems.append(f"{occurrence_id} -> {target} is not a row")
			elif target in repeats:
				problems.append(f"{occurrence_id} -> {target} is a repeat, not a primary")
			elif rows[target]["occurrenceStatus"] != rows[occurrence_id]["occurrenceStatus"]:
				problems.append(f"{occurrence_id} -> {target} mixes present and absent")
	return problems


def Load(path):
	return json.load(open(path, encoding="utf-8"))


def Compare(doc_id):
	# Rows where A and B disagree: on the role, on the links, or on the kind
	a, b = [{item["occurrenceID"]: item for item in Load(os.path.join(FOLDER, side, doc_id + ".json"))["repeats"]} for side in "AB"]
	differences = []
	for occurrence_id in DocumentRows(doc_id):
		in_a, in_b = a.get(occurrence_id), b.get(occurrence_id)
		if bool(in_a) != bool(in_b):
			differences.append((occurrence_id, "role"))
		elif in_a and set(in_a["repeats"]) != set(in_b["repeats"]):
			differences.append((occurrence_id, "links"))
		elif in_a and in_a["kind"] != in_b["kind"]:
			differences.append((occurrence_id, "kind"))
	return differences


def Inputs():
	occurrences, events = defaultdict(list), defaultdict(list)
	for name, groups in (("occurrence.csv", occurrences), ("event.csv", events)):
		for row in ReadRows(os.path.join(ROOT, name)):
			groups[row["doc_id"]].append(row)
	for doc_id in occurrences:
		for label, rows in (("occurrences", occurrences[doc_id]), ("events", events[doc_id])):
			columns = [column for column in rows[0] if column not in HIDDEN_COLUMNS and any(row[column] for row in rows)]
			with open(os.path.join(FOLDER, "input", f"{doc_id}_{label}.csv"), "w", encoding="utf-8", newline="") as output_file:
				writer = csv.DictWriter(output_file, fieldnames=columns, extrasaction="ignore")
				writer.writeheader()
				writer.writerows(rows)
	print(json.dumps([{"doc": doc_id, "records": len(rows)} for doc_id, rows in occurrences.items()]))


def self_check():
	rows = {key: {"occurrenceStatus": status} for key, status in (("d#1", "present"), ("d#2", "present"), ("d#3", "absent"))}
	mark = lambda *items: {"repeats": [{"occurrenceID": key, "repeats": links, "kind": "same"} for key, links in items]}
	assert Problems(mark(("d#2", ["d#1"])), rows) == []
	assert Problems(mark(("d#2", ["d#1"]), ("d#1", ["d#2"])), rows) and Problems(mark(("d#3", ["d#1"])), rows)
	assert Problems(mark(("d#2", [])), rows) and Problems(mark(("d#2", ["d#9"])), rows) and Problems(mark(("d#9", ["d#1"])), rows)


if __name__ == "__main__":
	self_check()
	command = sys.argv[1]
	if command == "check":
		marks = Load(sys.argv[2])
		problems = Problems(marks, DocumentRows(marks["doc_id"]))
		print("\n".join(problems[:40]) or f"ok: {len(marks['repeats'])} repeats of {len(DocumentRows(marks['doc_id']))} rows, {dict(Counter(item['kind'] for item in marks['repeats']))}")
		sys.exit(bool(problems))
	elif command == "compare":
		differences = Compare(sys.argv[2])
		print(len(differences), "differences", dict(Counter(kind for _, kind in differences)))
		for difference in differences:
			print(*difference)
	elif command == "inputs":
		Inputs()
