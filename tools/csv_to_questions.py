#!/usr/bin/env python3
"""CSV -> data/questions.json
Columns: id,subject,topic,difficulty,question,A,B,C,D,answer,explanation
subject = slug from data/subjects.json (dsa, web-dev, ...), difficulty = easy|moderate|difficult, answer = A|B|C|D
Usage: python3 tools/csv_to_questions.py my_mcqs.csv"""
import csv, json, sys, os
src = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "questions.json")
rows = []
for r in csv.DictReader(open(src, encoding="utf-8-sig")):
    rows.append({"id": r["id"].strip(), "s": r["subject"].strip(), "t": r["topic"].strip(),
                 "d": r["difficulty"].strip().lower(), "q": r["question"].strip(),
                 "o": [r[k].strip() for k in "ABCD"], "a": "ABCD".index(r["answer"].strip().upper()),
                 "e": r["explanation"].strip()})
json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows), "questions written. Now run: python3 build.py")
