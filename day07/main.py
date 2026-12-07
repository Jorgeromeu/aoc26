# %%
from __future__ import annotations

import re
from itertools import product

import numpy as np
from aocd.models import Puzzle
from attr import dataclass
from tqdm import tqdm

type Expr = At | Offset | Between


@dataclass
class At:
    pos: np.ndarray


@dataclass
class Offset:
    offset: np.ndarray
    to: str


@dataclass
class Between:
    left: str
    right: str


def parse_input(text: str) -> dict[str, Expr]:

    assignments = {}

    def parse_pos(pos_txt: str):
        x, y = pos_txt.split(",")
        pos = np.array([int(x), int(y)])
        return pos

    for line in text.split("\n"):
        variable, expr_text = line.split(" is ")

        if expr_text[0:2] == "at":
            pos = parse_pos(expr_text[2:])
            assignments[variable] = At(pos)

        elif "from" in expr_text:
            offset, to = expr_text.split(" from ")
            offset = parse_pos(offset)
            assignments[variable] = Offset(offset, to)

        elif "between" in expr_text:
            _, betw = expr_text.split("between ")
            l, r = betw.split(" and ")
            assignments[variable] = Between(l, r)

    return assignments


def eval_expr(e: Expr, assignments: dict[str, Expr]) -> np.ndarray:

    def lookup(k: str) -> np.ndarray:
        if k in assignments:
            return eval_expr(assignments[k], assignments)
        else:
            raise ValueError("variable not found")

    match e:
        case At(pos):
            return pos
        case Offset(offset, to):
            return offset + lookup(to)
        case Between(l, r):
            l_val = lookup(l)
            r_val = lookup(r)
            return ((r_val + l_val) / 2).astype(l_val.dtype)

    raise ValueError("err")



# %%
puzzle = Puzzle(year=2026, day=7)
input_data = puzzle.input_data
input_data = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

assignments = parse_input(input_data)

eval_expr(assignments["SHOVEL"], assignments)
