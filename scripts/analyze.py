#!/usr/bin/env python3
"""Derive the page's tables from data/leaderboard_scores.csv (GSMA Open Telco leaderboard).

Writes:
  data/featured.csv          models shown in the main chart (troubleshooting vs knowledge)
  data/benchmarks.csv        one row per benchmark: what it tests, best, median, spread
  data/version_changes.csv   same-vendor upgrades: change in knowledge vs troubleshooting
  data/findings.json         headline numbers quoted in the page text (for checking)
Then run scripts/build.py to inject them into index.html.
Standard library only.
"""
import csv, json, pathlib, statistics as st

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data"
B = ["teleqna", "teletables", "oranbench", "srsranbench", "telemath", "telelogs", "three_gpp"]
rows = list(csv.DictReader((D / "leaderboard_scores.csv").open(encoding="utf-8")))
for r in rows:
    for b in B + ["average"]:
        r[b] = float(r[b])
by = {r["model"]: r for r in rows}

FEATURED = [
    ("Telco-specialized", "fine-tuned on telecom data", ["OTel-LLM-8.3B-QnA", "LTM"]),
    ("Google", "frontier", ["gemini-3-pro-preview", "gemini-3.1-pro-preview", "gemini-2.5-pro"]),
    ("Anthropic", "frontier", ["claude-opus-4.6", "claude-opus-4.5", "claude-sonnet-4.5"]),
    ("OpenAI", "three releases of one family", ["gpt-5", "gpt-5.1", "gpt-5.2"]),
    ("xAI", "frontier", ["grok-4-fast"]),
    ("Open-weight", "self-hostable", ["qwen3-235b-a22b-2507", "llama-4-maverick", "deepseek-v3-0324", "qwen3-32b"]),
]
LABEL = {"OTel-LLM-8.3B-QnA": "AT&T OTel 8.3B", "LTM": "SoftBank LTM", "gemini-3-pro-preview": "Gemini 3 Pro",
         "gemini-3.1-pro-preview": "Gemini 3.1 Pro", "gemini-2.5-pro": "Gemini 2.5 Pro", "claude-opus-4.6": "Claude Opus 4.6",
         "claude-opus-4.5": "Claude Opus 4.5", "claude-sonnet-4.5": "Claude Sonnet 4.5", "gpt-5": "GPT-5", "gpt-5.1": "GPT-5.1",
         "gpt-5.2": "GPT-5.2", "grok-4-fast": "Grok 4 Fast", "qwen3-235b-a22b-2507": "Qwen3 235B", "llama-4-maverick": "Llama 4 Maverick",
         "deepseek-v3-0324": "DeepSeek V3", "qwen3-32b": "Qwen3 32B", "claude-opus-4.1": "Claude Opus 4.1", "grok-4.1-fast": "Grok 4.1 Fast"}
with (D / "featured.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["group", "group_note", "model", "label", "telelogs", "teleqna"])
    for g, note, ms in FEATURED:
        for m in ms:
            w.writerow([g, note, m, LABEL[m], by[m]["telelogs"], by[m]["teleqna"]])

INFO = {
    "teleqna": ("TeleQnA", "Multiple-choice questions on telecom standards", "Knowledge: answering engineers' questions"),
    "oranbench": ("ORANBench", "O-RAN architecture and specifications", "Knowledge: open RAN"),
    "srsranbench": ("srsRANBench", "srsRAN open-source RAN software", "Knowledge: RAN software"),
    "three_gpp": ("3GPP-TSG", "Classify 3GPP documents by working group", "Routing standards work"),
    "telemath": ("TeleMath", "Telecom maths: link budgets, throughput, signal processing", "Planning calculations"),
    "teletables": ("TeleTables", "Read tables in 3GPP specifications", "Looking up parameters in specs"),
    "telelogs": ("TeleLogs", "Root cause of 5G throughput drops from drive-test logs and cell configuration", "Troubleshooting (NOC root-cause analysis)"),
}
with (D / "benchmarks.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["benchmark", "tests", "ops_job", "best", "best_model", "median", "models_70_plus", "p10", "p90"])
    for b in sorted(B, key=lambda b: -st.median(r[b] for r in rows)):
        v = sorted(r[b] for r in rows); best = max(rows, key=lambda r: r[b])
        n = len(v)
        w.writerow([INFO[b][0], INFO[b][1], INFO[b][2], best[b], LABEL.get(best["model"], best["model"]), round(st.median(v), 1),
                    sum(x >= 70 for x in v), v[int(0.1 * n)], v[int(0.9 * n)]])

PAIRS = [("OpenAI", "gpt-5", "gpt-5.1"), ("OpenAI", "gpt-5.1", "gpt-5.2"), ("Google", "gemini-2.5-pro", "gemini-3-pro-preview"),
         ("Anthropic", "claude-opus-4.1", "claude-opus-4.5"), ("Anthropic", "claude-opus-4.5", "claude-opus-4.6"),
         ("xAI", "grok-4-fast", "grok-4.1-fast")]
with (D / "version_changes.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["provider", "from_model", "to_model", "teleqna_change_pts", "telelogs_change_pts", "telelogs_from", "telelogs_to"])
    for p, a, b in PAIRS:
        w.writerow([p, LABEL.get(a, a), LABEL.get(b, b), round(by[b]["teleqna"] - by[a]["teleqna"], 1),
                    round(by[b]["telelogs"] - by[a]["telelogs"], 1), by[a]["telelogs"], by[b]["telelogs"]])

strong = [r for r in rows if r["teleqna"] >= 80]
general = [r for r in rows if r["model"] != "OTel-LLM-8.3B-QnA"]
F = {
    "models": len(rows),
    "strong_knowledge_models": len(strong),
    "strong_knowledge_telelogs_min": min(r["telelogs"] for r in strong),
    "strong_knowledge_telelogs_max": max(r["telelogs"] for r in strong),
    "teleqna_top10_range": [sorted(r["teleqna"] for r in rows)[-10], max(r["teleqna"] for r in rows)],
    "telelogs_under_50": sum(r["telelogs"] < 50 for r in rows),
    "teleqna_under_50": sum(r["teleqna"] < 50 for r in rows),
    "telelogs_zero": [r["model"] for r in rows if r["telelogs"] == 0],
    "corr_teleqna_telelogs": round(st.correlation([r["teleqna"] for r in rows], [r["telelogs"] for r in rows]), 2),
    "corr_teleqna_telelogs_strong": round(st.correlation([r["teleqna"] for r in strong], [r["telelogs"] for r in strong]), 2),
    "best_general_telelogs": [max(general, key=lambda r: r["telelogs"])["model"], max(r["telelogs"] for r in general)],
    "otel_telelogs": by["OTel-LLM-8.3B-QnA"]["telelogs"],
}
(D / "findings.json").write_text(json.dumps(F, indent=1), encoding="utf-8")
print(json.dumps(F, indent=1))
