# %%
from itertools import product

from aocd.models import Puzzle
from attr import dataclass
from tqdm import tqdm


@dataclass(frozen=True)
class Append:
    digit: int


@dataclass(frozen=True)
class Mult:
    digit: int


@dataclass(frozen=True)
class Div:
    digit: int


@dataclass(frozen=True)
class Replace:
    source: int
    target: int


@dataclass(frozen=True)
class Oct:
    pass


@dataclass(frozen=True)
class Bksp:
    pass


type Instruction = Append | Mult | Div | Replace | Oct | Bksp


def parse_char(char_txt: str) -> Instruction:
    content = char_txt[1:-1]

    if content.isdigit():
        return Append(int(content))
    if content == "oct":
        return Oct()
    if content == "bksp":
        return Bksp()
    if content[0] == "*" and content[1:].isdigit():
        return Mult(int(content[1:]))
    if content[0] == "/" and content[1:].isdigit():
        return Div(int(content[1:]))
    if (
        len(content) == 4
        and content[1:3] == "->"
        and content[0].isdigit()
        and content[-1].isdigit()
    ):
        return Replace(int(content[0]), int(content[-1]))
    else:
        raise ValueError("error")


def parse_input(input_text: str) -> list[Instruction]:
    chars = input_text.strip("\n").split(" ")
    return [parse_char(c) for c in chars]


def apply_instruction(current: int, instruction: Instruction) -> int:

    match instruction:
        case Append(a):
            return int(str(current) + str(a))
        case Mult(a):
            return current * a
        case Div(a):
            return current // a
        case Replace(old, new):
            return int(str(current).replace(str(old), str(new)))
        case Bksp():
            if current == 0:
                return 0
            removed = str(current)[0:-1]
            if len(removed) <= 0:
                removed = "0"
            return int(removed)
        case Oct():
            return int(oct(current)[2:])


def apply_program(current: int, program: list[Instruction]) -> int:
    cur = current
    for instruction in program:
        next_val = apply_instruction(cur, instruction)

        # skip instruction if it makes it be longer than 4 digits
        if len(str(next_val)) > 4:
            continue

        cur = next_val
    return cur


def all_subsets_up_to_length_n(lst: list, n: int):
    all = []
    for level in range(1, n + 1):
        all += list(product(lst, repeat=level))
    return all


# %%

puzzle = Puzzle(year=2026, day=5)
input_data = puzzle.input_data
# input_data = "[9] [*9] [/2] [1->9] [oct] [bksp]"

instructions = parse_input(input_data)

visited = set()
stack = [0]

while stack:
    node = stack.pop()
    if node not in visited:
        visited.add(node)
        unvisited_children = {apply_program(node, [i]) for i in instructions} - visited
        stack += list(unvisited_children)

sum(visited)
