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
# input_data = """A is 1,1 from B
# B is 1,1 from A"""
input_data = puzzle.input_data

assignments = parse_input(input_data)

env = {}

for _ in range(10):
    print(len(env), len(assignments))

    # eval everything
    marked_for_deletion = []
    for lhs, e in assignments:
        result, env = eval_expr(e, env, assignments, set())
        if result is not None:
            env[lhs] = result
            marked_for_deletion.append((lhs, e))

    # remove all succesfully evaluated assigments
    # for pair in marked_for_deletion:
    #     assignments.remove(pair)

    # derive new assignments
    to_add = []
    for lhs, e in assignments:
        to_add.extend(derive_rules(lhs, e, env))

    for rule in to_add:
        assignments.add(rule)


for (tgt, e) in assignments:
    match e:
        case Offset(o, Variable(name)) if name == "X":
            print(e)
        case Between(Variable(l), Variable(r)) if l == "X" or r == "name":
            print(e)
