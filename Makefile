.ONESHELL:
SHELL := /bin/bash
PY := python
SEMANTIC ?= synonym

# Compute ROUGE-1/2/L and BERTScore over the playground set
eval-text:
	$(PY) src/evals/text_metrics.py --data data/eval/metric_playground.jsonl --report outputs/metric_playground_report.json --semantic-mode $(SEMANTIC)

# Compute F1 over structured extraction gold vs. predictions
eval-fields:
	$(PY) src/evals/f1_eval.py --gold data/eval/field_extraction_gold.jsonl --pred data/eval/field_extraction_pred.jsonl --report outputs/field_f1_report.json


# Create a Python 3.11 venv and install deps (macOS/Linux)
setup:
	bash scripts/setup.sh

# Same but also installs torch/transformers/bert-score
setup-bert:
	bash scripts/setup.sh bert
