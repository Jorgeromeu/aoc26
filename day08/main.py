# %%
from __future__ import annotations

import math

import sympy as sp
from tqdm import trange

part_2_bs = 100000000000000
seed = "rqfdhsgw"
pw_start = 1298
pw_length = 16
pw_start = pw_start + part_2_bs

# seed = "abcde"
# pw_start = 60
# pw_length = 8


def predict_length(seed: str, n: int):
    return len(seed) + (n * (n + 1)) // 2


def join(s: list[str]) -> str:
    return "".join(s)


def expand_str(seed: str, final_n: int, pbar=False):

    text = list(seed)

    for n in trange(1, final_n + 1, disable=not pbar):
        # n letters that start from the nth letter
        chunk = text[n - 1 : (n - 1) + n]
        # append reversed
        chunk.reverse()
        text += chunk

    return text


def minimum_n_to_reach_length(seed: str, min_length: int) -> int:
    n = sp.Symbol("n")
    ineq = len(seed) + (n * (n + 1)) / 2 > min_length
    sols = sp.solveset(ineq, n, domain=sp.S.Naturals)
    return sols.inf


pw_end = pw_start + pw_length

# smallest n to fit password
smallest_n = minimum_n_to_reach_length(seed, pw_end - 1)
smallest_n_start = minimum_n_to_reach_length(seed, pw_start - 1)

if smallest_n != smallest_n_start:
    print("need different approach")

chunk_start = smallest_n
chunk_end = smallest_n + smallest_n

n_for_prefix = minimum_n_to_reach_length(seed, chunk_end)
expanded_prefix = expand_str(seed, n_for_prefix, pbar=True)

chunk = expanded_prefix[chunk_start - 1 : chunk_end - 1]
chunk = list(reversed(chunk))
# %%

full_length = predict_length(seed, smallest_n)


def to_chunk_index(global_index: int):
    return -(full_length - global_index + 1)


pw = chunk[to_chunk_index(pw_start) : to_chunk_index(pw_end)]
print(join(pw))
