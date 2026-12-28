"""Évaluation légère du pipeline RAG (Recall@k et latence) sur un jeu FR / Darija / Arabizi."""

import argparse
import time
from dataclasses import dataclass

from backend.rag.store import QdrantRAGStore


@dataclass
class EvalCase:
    query: str
    expected_keywords: list[str]
    tenant_id: str = "BRIDGE"


DEFAULT_EVAL_CASES: list[EvalCase] = [
    EvalCase(
        query="Comment obtenir mon RIB ?",
        expected_keywords=["rib", "20"],
    ),
    EvalCase(
        query="Kifech nchof le RIB ta3i ?",
        expected_keywords=["rib", "compte"],
    ),
    EvalCase(
        query="Comment bloquer ma carte en cas de perte ?",
        expected_keywords=["opposition", "bloquer", "carte"],
    ),
    EvalCase(
        query="Combien de temps prend un virement interbancaire ?",
        expected_keywords=["virement", "jours"],
    ),
    EvalCase(
        query="Quels sont les horaires d'ouverture de mon agence ?",
        expected_keywords=["dimanche", "jeudi", "8h30"],
    ),
    EvalCase(
        query="Qu'est-ce que WimPay ?",
        expected_keywords=["wimpay", "paiement"],
    ),
]


def run_eval(top_k: int = 4, tenant_id: str = "BRIDGE") -> dict:
    store = QdrantRAGStore()
    hits = 0
    total_ms = 0.0
    details = []

    for case in DEFAULT_EVAL_CASES:
        t0 = time.perf_counter()
        results = store.search(case.query, tenant_id=tenant_id, top_k=top_k, score_threshold=0.0)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        total_ms += elapsed_ms

        joined = " ".join(r["text"].lower() for r in results)
        matched = any(kw.lower() in joined for kw in case.expected_keywords)
        if matched:
            hits += 1
        details.append(
            {
                "query": case.query,
                "hit": matched,
                "latency_ms": round(elapsed_ms, 1),
                "top_score": results[0]["score"] if results else 0.0,
            }
        )

    recall = hits / len(DEFAULT_EVAL_CASES) if DEFAULT_EVAL_CASES else 0.0
    avg_ms = total_ms / len(DEFAULT_EVAL_CASES) if DEFAULT_EVAL_CASES else 0.0
    return {
        "total": len(DEFAULT_EVAL_CASES),
        "hits": hits,
        "recall_at_k": round(recall, 3),
        "top_k": top_k,
        "avg_latency_ms": round(avg_ms, 1),
        "details": details,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mini évaluation RAG hybride Qdrant (Recall@k)")
    parser.add_argument("--top-k", type=int, default=4)
    parser.add_argument("--tenant", default="BRIDGE")
    args = parser.parse_args()
    report = run_eval(top_k=args.top_k, tenant_id=args.tenant)
    print(
        f"Recall@{report['top_k']}: {report['hits']}/{report['total']} "
        f"({report['recall_at_k'] * 100:.1f}%) | Latence moyenne: {report['avg_latency_ms']} ms"
    )
    for row in report["details"]:
        flag = "OK" if row["hit"] else "MISS"
        print(f"  [{flag}] ({row['latency_ms']} ms, top={row['top_score']}) {row['query']}")
