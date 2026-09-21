import json
from pathlib import Path

from app.services.embedding_service import embed_query
from app.services.faiss_vector_store import (
    load_vector_store,
    search_vectors,
)
from app.services.reranker_service import rerank

EVAL_PATH = Path("tests/data/retrieval_eval_cases.json")

RETRIEVE_TOP_K = 4
FINAL_TOP_K = 3
MIN_RERANK_SCORE = 0.1


def is_expected(
    result: dict,
    expected_source: str,
    expected_page: int,
) -> bool:

    metadata = result.get("metadata", {})

    return (
        metadata.get("source") == expected_source
        and metadata.get("page") == expected_page
    )


def main():

    load_vector_store()

    cases = json.loads(EVAL_PATH.read_text(encoding="utf-8"))

    for case in cases:

        question = case["question"]
        expected_source = case["expected_source"]
        expected_page = case["expected_page"]

        query_vector = embed_query(question)

        # 1. FAISS 粗召回
        candidates = search_vectors(
            query_vector,
            top_k=RETRIEVE_TOP_K,
        )

        # 2. Reranker
        reranked = rerank(
            question,
            candidates,
            top_k=RETRIEVE_TOP_K,
        )

        # 3. Threshold
        final_results = [
            result for result in reranked if result["rerank_score"] >= MIN_RERANK_SCORE
        ][:FINAL_TOP_K]

        print("\n" + "=" * 70)
        print("Question:", question)

        if expected_source is None:
            print("Expected: NO ANSWER")
            print(
                "Final result count:",
                len(final_results),
            )
            continue

        faiss_hit = any(
            is_expected(
                result,
                expected_source,
                expected_page,
            )
            for result in candidates
        )

        rerank_top1_hit = bool(reranked) and is_expected(
            reranked[0],
            expected_source,
            expected_page,
        )

        final_hit = any(
            is_expected(
                result,
                expected_source,
                expected_page,
            )
            for result in final_results
        )

        print(f"Expected: " f"{expected_source} " f"Page {expected_page}")

        print("FAISS Hit@4:", faiss_hit)
        print(
            "Reranker Top1:",
            rerank_top1_hit,
        )
        print("Final Hit:", final_hit)

        print("\nTop Results:")

        for index, result in enumerate(
            reranked,
            start=1,
        ):
            metadata = result["metadata"]

            print(
                index,
                metadata.get("source"),
                metadata.get("page"),
                "similarity=",
                round(
                    result["similarity"],
                    4,
                ),
                "rerank=",
                round(
                    result["rerank_score"],
                    4,
                ),
            )


if __name__ == "__main__":
    main()
