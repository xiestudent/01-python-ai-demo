import time

import faiss
import numpy as np

# -------------------------
# 参数
# -------------------------

VECTOR_COUNT = 10_000
DIMENSION = 512
QUERY_COUNT = 100
TOP_K = 10


# -------------------------
# 1. 随机生成向量
# -------------------------

np.random.seed(42)

vectors = np.random.random((VECTOR_COUNT, DIMENSION)).astype("float32")

queries = np.random.random((QUERY_COUNT, DIMENSION)).astype("float32")


# 做归一化
# 这样 Inner Product 就等于 Cosine Similarity
faiss.normalize_L2(vectors)
faiss.normalize_L2(queries)


print("向量数量：", VECTOR_COUNT)
print("向量维度：", DIMENSION)
print("Query 数量：", QUERY_COUNT)


# ============================================================
# 2. IndexFlatIP
# ============================================================

print("\n========== IndexFlatIP ==========")


flat_index = faiss.IndexFlatIP(DIMENSION)


start = time.perf_counter()

flat_index.add(vectors)

flat_build_time = time.perf_counter() - start


start = time.perf_counter()

flat_scores, flat_indices = flat_index.search(
    queries,
    TOP_K,
)

flat_search_time = time.perf_counter() - start


print(
    "建索引耗时：",
    round(flat_build_time * 1000, 2),
    "ms",
)

print(
    "100 次查询耗时：",
    round(flat_search_time * 1000, 2),
    "ms",
)

print(
    "平均每次查询：",
    round(
        flat_search_time / QUERY_COUNT * 1000,
        4,
    ),
    "ms",
)


# ============================================================
# 3. HNSW
# ============================================================

print("\n========== HNSW ==========")


M = 16

hnsw_index = faiss.IndexHNSWFlat(
    DIMENSION,
    M,
    faiss.METRIC_INNER_PRODUCT,
)

hnsw_index.hnsw.efConstruction = 40
hnsw_index.hnsw.efSearch = 256


start = time.perf_counter()

hnsw_index.add(vectors)

hnsw_build_time = time.perf_counter() - start


start = time.perf_counter()

hnsw_scores, hnsw_indices = hnsw_index.search(
    queries,
    TOP_K,
)

hnsw_search_time = time.perf_counter() - start


print(
    "建索引耗时：",
    round(hnsw_build_time * 1000, 2),
    "ms",
)

print(
    "100 次查询耗时：",
    round(hnsw_search_time * 1000, 2),
    "ms",
)

print(
    "平均每次查询：",
    round(
        hnsw_search_time / QUERY_COUNT * 1000,
        4,
    ),
    "ms",
)


# ============================================================
# 4. 计算 Recall@K
# ============================================================

correct = 0
total = QUERY_COUNT * TOP_K


for flat_result, hnsw_result in zip(
    flat_indices,
    hnsw_indices,
):

    flat_set = set(flat_result)

    for index in hnsw_result:
        if index in flat_set:
            correct += 1


recall = correct / total


print("\n========== 对比 ==========")

print(
    f"Recall@{TOP_K}:",
    round(recall * 100, 2),
    "%",
)


print(
    "查询加速倍数：",
    round(
        flat_search_time / hnsw_search_time,
        2,
    ),
    "倍",
)
