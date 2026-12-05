# %%
import numpy as np
from aocd.models import Puzzle
from einops import rearrange
from tqdm import tqdm

def parse_barcode(barcode: str) -> np.ndarray:
    return np.array([c for c in barcode])


def stack_barcode(barcode: np.ndarray, width: int):
    # pad with ? until divisible by width
    padding_length = width - (len(barcode) % width)
    padding = np.array(['?'] * padding_length)
    padded = np.concat([barcode, padding])

    # stack by width
    return rearrange(padded, '(h w) -> h w', w=width)


def are_cols_compatible(stacked: np.ndarray):

    # check all cols are comatible
    for i in range(stacked.shape[1]):
        col = stacked[:,i]
        n_distinct = len(set(np.unique(col)) - set('?'))
        if n_distinct > 1:
            return False

    return True

def solve_barcode(barcode: np.ndarray, pbar=False) -> int:

    for width in tqdm(range(1, len(barcode)), disable=not pbar):
        stacked = stack_barcode(barcode, width)
        valid = are_cols_compatible(stacked)

        if valid:
            return width

    return len(barcode)


puzzle = Puzzle(year=2026, day=4)
input_data = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
input_data = puzzle.input_data

full_barcode = input_data.replace('\n', '')
barcode = parse_barcode(full_barcode)

solve_barcode(barcode, pbar=True)
