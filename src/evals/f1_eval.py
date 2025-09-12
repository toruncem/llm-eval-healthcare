import argparse, json, os, re

def f1(p_set, g_set):
    if not p_set and not g_set:
        return 1.0
    tp = len(p_set & g_set)
    prec = tp / len(p_set) if p_set else 0.0
    rec = tp / len(g_set) if g_set else 0.0
    return 0.0 if (prec + rec == 0) else 2*prec*rec/(prec+rec)

def norm_list(x):
    return set([s.strip().lower() for s in x if s and isinstance(s, str)])

def toks(s):
    return set([t for t in re.findall(r"[A-Za-z0-9]+", (s or '').lower()) if len(t) > 2])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gold', required=True)
    ap.add_argument('--pred', required=True)
    ap.add_argument('--report', required=True)
    args = ap.parse_args()

    gold = {j['id']: j['gold'] for j in map(json.loads, open(args.gold))}
    preds = {j['id']: j['prediction'] for j in map(json.loads, open(args.pred))}

    p_scores, m_scores, a_scores, plan_scores = [], [], [], []
    for k, g in gold.items():
        p = preds.get(k, {"problems": [], "medications": [], "allergies": [], "plan": ""})
        p_scores.append(f1(norm_list(p.get('problems', [])),   norm_list(g.get('problems', []))))
        m_scores.append(f1(norm_list(p.get('medications', [])),norm_list(g.get('medications', []))))
        a_scores.append(f1(norm_list(p.get('allergies', [])),  norm_list(g.get('allergies', []))))
        plan_scores.append(f1(toks(p.get('plan','')),          toks(g.get('plan',''))))

    macro = sum(p_scores + m_scores + a_scores + plan_scores) / (len(p_scores + m_scores + a_scores + plan_scores) or 1)

    report = {
        "field_f1": {
            "problems": sum(p_scores)/len(p_scores),
            "medications": sum(m_scores)/len(m_scores),
            "allergies": sum(a_scores)/len(a_scores),
            "plan": sum(plan_scores)/len(plan_scores),
            "macro": macro
        }
    }

    os.makedirs(os.path.dirname(args.report), exist_ok=True)
    json.dump(report, open(args.report, "w"), indent=2)
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
