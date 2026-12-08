# %%
from __future__ import annotations

from aocd.models import Puzzle

from day07.lib import AssignmentsSet, Between, Expr, Offset, Value, Variable, Vec2

type Env = dict[str, Vec2]


def parse_input(text: str) -> AssignmentsSet:

    assignments = AssignmentsSet()

    def parse_pos(pos_txt: str):
        x, y = pos_txt.split(",")
        return Vec2(int(x), int(y))

    for line in text.split("\n"):
        variable, expr_text = line.split(" is ")

        if expr_text[0:2] == "at":
            pos = parse_pos(expr_text[2:])
            assignments.add((variable, Value(pos)))

        elif "from" in expr_text:
            offset, to = expr_text.split(" from ")
            offset = parse_pos(offset)
            assignments.add((variable, Offset(offset, Variable(to))))

        elif "between" in expr_text:
            _, betw = expr_text.split("between ")
            l, r = betw.split(" and ")
            assignments.add((variable, Between(Variable(l), Variable(r))))

    return assignments


def union_envs(envs: list[Env]) -> Env:
    new_env = {}
    for env in envs:
        for k, v in env.items():
            new_env[k] = v
    return new_env


def eval_expr(
    e: Expr, env: Env, assignments: AssignmentsSet, resolving: set[str]
) -> tuple[Vec2 | None, Env]:

    match e:
        # base case
        case Value(pos):
            return pos, env

        case Variable(name):
            if name in resolving:
                return None, env

            # direct lookup
            if name in env:
                return env[name], env

            # recursively compute in assignments
            else:
                var_assignments = assignments.to_tgt(name)
                if var_assignments is None:
                    return None, env

                # evaluate until we find
                for var_assignment in var_assignments:
                    r, new_env = eval_expr(
                        var_assignment, env, assignments, resolving | {name}
                    )
                    if r is not None:
                        new_env[name] = r
                        return r, new_env

        case Offset(offset, to):
            to_val, new_env = eval_expr(to, env, assignments, resolving)
            if to_val is not None:
                return offset + to_val, new_env

        case Between(l, r):
            l_val, l_env = eval_expr(l, env, assignments, resolving)
            r_val, r_env = eval_expr(r, env, assignments, resolving)
            if l_val is not None and r_val is not None:
                midpoint = (r_val + l_val) // 2
                return midpoint, union_envs([l_env, r_env])

    return None, env


def derive_rules(lhs: str, e: Expr, env: Env) -> list[tuple[str, Expr]]:
    match e:
        case Offset(offset, Variable(x)):
            return [(x, Offset(-offset, Variable(lhs)))]

        case Between(Variable(l), Variable(r)) if l in env and lhs in env:
            l_to_lhs = env[lhs] - env[l]
            return [
                (r, Offset(l_to_lhs, Variable(lhs))),
                (r, Offset(2 * l_to_lhs, Variable(l))),
            ]

        case Between(Variable(l), Variable(r)) if r in env and lhs in env:
            r_to_lhs = env[lhs] - env[r]
            return [
                (l, Offset(r_to_lhs, Variable(lhs))),
                (l, Offset(2 * r_to_lhs, Variable(r))),
            ]

    return []


puzzle = Puzzle(year=2026, day=7)
input_data = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
input_data = puzzle.input_data

import sympy as sp

assignments = parse_input(input_data)

# gather symbols
var_names = set()
for lhs, expr in assignments:
    var_names.add(lhs)
    match expr:
        case Offset(_, Variable(a)):
            var_names.add(a)
        case Between(Variable(l), Variable(r)):
            var_names.add(l)
            var_names.add(r)


def symbols(name: str):
    return sp.Symbol(f"{name}x"), sp.Symbol(f"{name}y")


all_eqs = []
all_symbols = set()
for lhs, expr in assignments:
    lhs_x, lhs_y = symbols(lhs)
    all_symbols |= {lhs_x, lhs_y}

    match expr:
        case Value(v):
            eqs = [
                sp.Eq(lhs_x, v.x),
                sp.Eq(lhs_y, v.y),  # lhs = v
            ]
            all_eqs.extend(eqs)

        case Offset(offset, Variable(a)):
            a_x, a_y = symbols(a)
            eqs = [
                sp.Eq(lhs_x, a_x + offset.x),
                sp.Eq(lhs_y, a_y + offset.y),  # lhs = a + offset
            ]
            all_eqs.extend(eqs)
            all_symbols |= {a_x, a_y}

        case Between(Variable(l), Variable(r)):
            l_x, l_y = symbols(l)
            r_x, r_y = symbols(r)
            eqs = [
                sp.Eq(l_x, 2 * lhs_x - r_x),
                sp.Eq(l_y, 2 * lhs_y - r_y),  # l = 2lhs - r
                sp.Eq(r_x, 2 * lhs_x - l_x),
                sp.Eq(r_y, 2 * lhs_y - l_y),  # r = 2lhs - l
            ]
            all_eqs.extend(eqs)
            all_symbols |= {l_x, l_y, r_x, r_y}

# %%
import numpy as np

A, b = sp.linear_eq_to_matrix(all_eqs, list(all_symbols))

A = np.array(A.tolist(), dtype=float)
b = np.array(b.tolist(), dtype=float).ravel()

# %%

x, res, rank, _ = np.linalg.lstsq(A, b, rcond=None)

# solution = sp.solve(all_eqs, all_symbols)
# solution
# %%

var_name = "X"

for i, symbol in enumerate(list(all_symbols)):
    if symbol.name == f"{var_name}x":
        x_idx = i
    if symbol.name == f"{var_name}y":
        y_idx = i

x[x_idx], x[y_idx]
