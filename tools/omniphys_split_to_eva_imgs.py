"""Convert an OmniPhys split file (data/splits/{test,valid}.json, flat `generated_questions`)
into the format read by `ominiprompt/evaluate/eva_imgs.py`
(`generated_questions: [{"sample": 0, "questions": [...]}]`). Questions/answers unchanged.

usage: python tools/omniphys_split_to_eva_imgs.py <split.json> <out.json>
"""
import json
import sys

src, out = sys.argv[1], sys.argv[2]
data = json.load(open(src, encoding="utf-8"))
conv = []
for item in data:
    qs = item["generated_questions"]
    if qs and isinstance(qs[0], dict) and "questions" in qs[0]:
        conv.append(item)  # already in eva_imgs format
        continue
    conv.append({**item, "generated_questions": [{"sample": 0, "questions": qs}]})
json.dump(conv, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(len(conv), "items ->", out, "| questions:", sum(len(g["questions"]) for i in conv for g in i["generated_questions"]))
