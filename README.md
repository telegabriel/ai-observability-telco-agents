# AI observability for network operations

**An AI model can ace telecom exams and still miss the root cause.** That's why AI agents in
network operations need observability.

An analysis of open benchmark scores for **85 AI models on 7 telecom tasks** (GSMA Open Telco
leaderboard, May 2026), turned into six signals to monitor before an AI agent touches the network
and a calculator for when an AI root-cause agent saves time or costs it.

- **Live page:** https://gabrielalcedo.com/library/ai-observability-telco-agents
- **This repo's page (GitHub Pages):** https://telegabriel.github.io/ai-observability-telco-agents/

![Knowledge vs troubleshooting for leading AI models](images/cover.png)

## Problem
Operators are piloting AI agents for network operations: triaging alarms, finding root causes,
drafting configurations. Model choice is often based on general or telecom knowledge scores. But
an agent is only useful if it gets *operational* tasks right, and keeps getting them right as
models, prompts and the network change.

## Reasoning
Compare, model by model, a knowledge benchmark (TeleQnA, multiple-choice questions on standards)
with an operations benchmark (TeleLogs, root cause of a 5G throughput drop from drive-test data and
cell configuration). Then look at how scores move between releases of the same model family.

## Proof
| Finding | Evidence |
|---|---|
| Knowledge doesn't predict troubleshooting | The 28 models scoring 80%+ on TeleQnA range from **16% to 96%** on TeleLogs |
| Upgrades can silently regress | GPT-5 → GPT-5.1: knowledge **−1.1 pts**, root cause **−62 pts** (78% → 16%) |
| Operations tasks are far from solved | **65 of 85** models score under 50% on TeleLogs (vs 8 of 85 on TeleQnA); nobody reaches 70% on TeleTables |
| Specialization beats size | AT&T's open 8.3B telco-tuned model: **96%** on TeleLogs vs **86%** for the best general model |

## Business outcome
- **Cost / time:** with illustrative inputs (1,000 incidents a month, 40 minutes saved per correct
  diagnosis, 60 lost per wrong one, $90/hour), an agent at 78% accuracy nets about **+300 engineer
  hours ($27,000) a month**. The same agent after an unnoticed drop to 16% costs about
  **−$66,000 a month**. Break-even accuracy is 60%.
- **Better decisions:** pick models on accuracy for *your* tasks, gate every upgrade, and consider
  smaller specialized models that are cheaper to run.
- **Risk:** catch invalid outputs and regressions before they reach a live network.

## Six signals to observe
1. Accuracy on your own incidents (golden set of resolved tickets)
2. A regression gate on every model, prompt or tool change
3. Valid, usable output (parse / schema-validation rate)
4. Knowing when not to answer (abstention, escalation, human override)
5. Cost and latency per resolved incident (tokens, calls, seconds)
6. Drift as the network changes (accuracy by region, vendor, release)

Each maps to telemetry named in the OpenTelemetry GenAI semantic conventions (development status),
e.g. `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.usage.input_tokens`.

## What's in this repo
```
index.html                  the interactive page (chart, tables, signals, calculator)
embed/framer-embed.html     light-mode copy for HTML embeds (Framer, Webflow, Notion, etc.)
data/leaderboard_scores.csv source data: 85 models × 7 benchmarks + average
data/featured.csv           models in the main chart          (generated)
data/benchmarks.csv         per-benchmark summary             (generated)
data/version_changes.csv    same-vendor upgrade changes       (generated)
data/findings.json          headline numbers used in the text (generated)
scripts/analyze.py          derives the tables from the source data
scripts/build.py            injects data into index.html and rebuilds the embed
images/cover.png            cover chart for posts and slides
```

## Reproduce or update
```bash
python3 scripts/analyze.py   # recompute tables and headline numbers from data/leaderboard_scores.csv
python3 scripts/build.py     # update index.html and embed/framer-embed.html
```
To refresh with a newer leaderboard, replace `data/leaderboard_scores.csv` (same columns) and run
both scripts, then check the headline numbers in `data/findings.json` against the page text.

## Method and caveats
- Scores are one snapshot of the GSMA Open Telco leaderboard (dataset `GSMA/leaderboard`,
  Apache-2.0), as mirrored by BenchmarkList on May 6, 2026. `average` is the mean of the 7 scores.
- Benchmarks aren't production. TeleLogs is synthetic (drive-test data, choose 1 of 8 root causes,
  downlink throughput below 600 Mbps).
- Scores depend on the evaluation harness (prompt format, answer parsing). Some outliers, such as
  Claude Sonnet 4.6 at 44.8% on TeleQnA, are more likely evaluation issues than lost knowledge,
  which is itself the argument for observing the whole pipeline.
- A 0% score can reflect answers the grader couldn't read as well as wrong answers.
- The calculator's time and cost inputs are assumptions, not measurements.

## Sources
- GSMA, Open Telco Leaderboard Scores, https://huggingface.co/datasets/GSMA/leaderboard (mirror: https://benchmarklist.com/benchmarks/gsma_open_telco/)
- GSMA, Open-Telco LLM Benchmarks ranks frontier AI models for Telco AI (Nov 3, 2025)
- GSMA benchmark datasets `ot_sample_data` / `ot-full` (task descriptions)
- Sana et al., Reasoning Language Models for Root Cause Analysis in 5G Wireless Networks, arXiv:2507.21974 (TeleLogs)
- OTel: Open Telco AI Datasets, Benchmarks, and Models, arXiv:2610.07766
- OpenTelemetry semantic conventions for generative AI (development status)

## License
Code: [MIT](LICENSE). Analysis, charts and images: [CC BY 4.0](LICENSE-CONTENT.md), credit
"Gabriel Alcedo Ascencios, gabrielalcedo.com". Leaderboard scores: GSMA dataset under Apache-2.0;
benchmark results belong to their evaluators.

## Contributing
New leaderboard snapshot, a mistake, or production results to compare? Open an issue or a pull
request. See [CONTRIBUTING.md](CONTRIBUTING.md).

---
Built by **Gabriel Alcedo Ascencios**: network strategy, data science and telecom partnerships.
[gabrielalcedo.com](https://gabrielalcedo.com) · [LinkedIn](https://www.linkedin.com/in/gabriel-alcedo)
