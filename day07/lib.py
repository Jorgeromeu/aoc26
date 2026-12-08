from collections import defaultdict
from collections.abc import MutableSet
from dataclasses import dataclass
from numbers import Integral


@dataclass(frozen=True, slots=True)
class Vec2:
    x: int
    y: int

    def __add__(self, o):
        if not isinstance(o, Vec2):
            return NotImplemented
        return Vec2(self.x + o.x, self.y + o.y)

    def __sub__(self, o):
        if not isinstance(o, Vec2):
            return NotImplemented
        return Vec2(self.x - o.x, self.y - o.y)

    def __mul__(self, k):
        if not isinstance(k, Integral) or isinstance(k, bool):
            return NotImplemented
        return Vec2(self.x * int(k), self.y * int(k))

    __rmul__ = __mul__

    def __floordiv__(self, k):
        if not isinstance(k, Integral) or isinstance(k, bool):
            return NotImplemented
        return Vec2(self.x // int(k), self.y // int(k))

    def __neg__(self):
        return Vec2(-self.x, -self.y)

    def __abs__(self):
        return (self.x**2 + self.y**2) ** 0.5

    def __iter__(self):
        yield self.x
        yield self.y


type Expr = Value | Variable | Offset | Between


@dataclass(frozen=True)
class Value:
    pos: Vec2


@dataclass(frozen=True)
class Variable:
    name: str


@dataclass(frozen=True)
class Offset:
    offset: Vec2
    to: Expr


@dataclass(frozen=True)
class Between:
    left: Expr
    right: Expr


class AssignmentsSet(MutableSet):
    _by_tgt: defaultdict[str, set[Expr]]
    _n: int

    def __init__(self, assignments=()):
        self._by_tgt = defaultdict(set)
        self._n = 0
        for tgt, e in assignments:
            self._by_tgt[tgt].add(e)

    def __contains__(self, assignment):
        tgt, e = assignment
        return e in self._by_tgt.get(tgt)

    def __iter__(self):
        for tgt, es in self._by_tgt.items():
            for e in es:
                yield (tgt, e)

    def __len__(self):
        return self._n

    def add(self, p):
        tgt, e = p
        s = self._by_tgt[tgt]
        if e not in s:
            s.add(e)
            self._n += 1

    def discard(self, p):
        tgt, e = p
        s = self._by_tgt.get(tgt)
        if s and e in s:
            s.remove(e)
            self._n -= 1

    def to_tgt(self, tgt: str):
        return frozenset(self._by_tgt.get(tgt, ()))

    def __repr__(self):
        return repr(set(self.__iter__()))
