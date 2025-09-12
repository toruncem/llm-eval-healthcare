import argparse, json, os, re
from statistics import mean
from typing import List, Dict, Tuple
from rouge_score import rouge_scorer

# --- Lightweight semantic fallback (no torch): SynonymSim ---
# Map common clinical synonyms to canonical forms; extend as needed.
SYN_MAP = {
    "angina": "chest_pain",
    "chest pain": "chest_pain",
    "dyspnea": "shortness_of_breath",
    "shortness of breath": "shortness_of_breath",
    "mi": "myocardial_infarction",
    "heart attack": "myocardial_infarction",
    "hypertension": "high_blood_pressure",
    "high blood pressure": "high_blood_pressure",
    "fever": "fever",
    "pyrexia": "fever",
    "cva": "stroke",
    "stroke": "stroke",
}

def normalize_synonyms(text: str) -> str:
    t = text.lower()
    # Replace multi-word first to avoid splitting issues
    multi = sorted([k for k in SYN_MAP.keys() if " " in k], key=len, reverse=True)
    for k in multi:
        t = re.sub(r"\b" + re.escape(k) + r"\b", SYN_MAP[k], t)
    # Then single words
    for k in [k for k in SYN_MAP.keys() if " " not in k]:
        t = re.sub(r"\b" + re.escape(k) + r"\b", SYN_MAP[k], t)
    return t

def jaccard_similarity(a_tokens: List[str], b_tokens: List[str]) -> float:
    A, B = set(a_tokens), set(b_tokens)
    if not A and not B:
        return 1.0
    return len(A & B) / len(A | B)

def tokenize_simple(text: str) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2]

def compute_synonymsim(refs: List[str], cands: List[str]) -> Dict[str, float]:
    sims = []
    for r, c in zip(refs, cands):
        r_norm = tokenize_simple(normalize_synonyms(r))
        c_norm = tokenize_simple(normalize_synonyms(c))
        sims.append(jaccard_similarity(r_norm, c_norm))
    return {"synonymsim": sum(sims)/len(sims)}

# --- Optional true BERTScore (requires torch/transformers) ---
def try_compute_bertscore(refs: List[str], cands: List[str], model: str):
    try:
        from bert_score import score as bert_score
        import torch  # noqa: F401
    except Exception as e:
        return {"available": False, "error": str(e)}
    P, R, F1 = bert_score(cands, refs, lang="en", model_type=model, rescale_with_baseline=True)
    return {"available": True, "precision": float(P.mean()), "recall": float(R.mean()), "f1": float(F1.mean()), "model": model}

def compute_rouge(refs: List[str], cands: List[str]):
    scorer = rouge_scorer.RougeScorer(['rouge1','rouge2','rougeL'], use_stemmer=True)
    r1, r2, rL = [], [], []
    for r, c in zip(refs, cands):
        s = scorer.score(r, c)
        r1.append(s['rouge1'].fmeasure)
        r2.append(s['rouge2'].fmeasure)
        rL.append(s['rougeL'].fmeasure)
    return {'rouge1': sum(r1)/len(r1), 'rouge2': sum(r2)/len(r2), 'rougeL': sum(rL)/len(rL)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/eval/metric_playground.jsonl")
    ap.add_argument("--report", default="outputs/metric_playground_report.json")
    ap.add_argument("--semantic-mode", choices=["synonym","bert","none"], default="synonym")
    ap.add_argument("--bert-model", default="microsoft/deberta-large-mnli")
    args = ap.parse_args()

    refs, cands, ids = [], [], []
    with open(args.data) as f:
        for line in f:
            j = json.loads(line)
            ids.append(j["id"]); refs.append(j["reference"]); cands.append(j["candidate"])

    rouge = compute_rouge(refs, cands)

    semantic = {}
    if args.semantic_mode == "synonym":
        semantic = compute_synonymsim(refs, cands)
    elif args.semantic_mode == "bert":
        semantic = try_compute_bertscore(refs, cands, model=args.bert_model)
    else:
        semantic = {"note": "semantic similarity disabled"}

    # Per-example (ROUGE-1 and SynonymSim only, to keep it lightweight)
    per_example = []
    scorer = rouge_scorer.RougeScorer(['rouge1','rouge2','rougeL'], use_stemmer=True)
    for i, (r, c) in enumerate(zip(refs, cands)):
        rs = scorer.score(r, c)
        item = {
            "id": ids[i],
            "reference": r,
            "candidate": c,
            "rouge1_f": rs['rouge1'].fmeasure,
            "rouge2_f": rs['rouge2'].fmeasure,
            "rougeL_f": rs['rougeL'].fmeasure
        }
        if args.semantic_mode == "synonym":
            item["synonymsim"] = compute_synonymsim([r],[c])["synonymsim"]
        per_example.append(item)

    report = {"aggregate": {"rouge": rouge, "semantic": semantic}, "per_example": per_example}
    os.makedirs(os.path.dirname(args.report), exist_ok=True)
    with open(args.report, "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
