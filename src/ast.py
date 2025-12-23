"""Abstract syntax tree definitions for the ADL grammar."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


class SetExpr:
    """Base class for all set expressions."""

    def list(self) -> list['Atom']:
        raise NotImplementedError()

    def build(self) -> set[str]:
        raise NotImplementedError()


class Atom:
    """Base class for atomic expressions."""

    def neg(self) -> 'Atom':
        raise NotImplementedError()

    def to_asp(self) -> str:
        raise NotImplementedError()


class Rule:
    """Base class for all rule variants."""
    ...


@dataclass(frozen=True)
class Program:
    """Container for the full ADL program."""

    actions: SetExpr
    fluents: SetExpr
    rules: List[Rule]
    initial_state: SetExpr
    goal_state: SetExpr


@dataclass(frozen=True)
class SetLiteral(SetExpr):
    """Explicit collection of atoms."""

    elements: List[Atom]

    def list(self) -> list[Atom]:
        return self.elements

    def build(self) -> set[str]:
        return set(el.to_asp() for el in self.elements)


@dataclass(frozen=True)
class Identifier(Atom):
    """Named symbol."""

    name: str

    def neg(self) -> Atom:
        return NegatedAtom(self)

    def to_asp(self) -> str:
        return self.name


@dataclass(frozen=True)
class IntegerAtom(Atom):
    """Integer literal atom."""

    value: int

    def neg(self) -> Atom:
        raise RuntimeError("Cannot negate an integer")

    def to_asp(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class FunctionCall(Atom):
    """Unary function application."""

    function: str
    argument: Atom

    def neg(self) -> Atom:
        return NegatedAtom(self)

    def to_asp(self) -> str:
        return f"{self.function}({self.argument.to_asp()})"


@dataclass(frozen=True)
class NegatedAtom(Atom):
    """Negation of a named symbol."""

    operand: Identifier

    def neg(self) -> Atom:
        return self.operand

    def to_asp(self) -> str:
        return f"neg({self.operand.to_asp()})"


@dataclass(frozen=True)
class CausedRule(Rule):
    """Rule of the form `caused(set, atom)`."""

    conditions: SetExpr
    effect: Atom


@dataclass(frozen=True)
class CausesRule(Rule):
    """Rule of the form `causes(atom, atom, set)`."""

    subject: Atom
    consequence: Atom
    conditions: SetExpr


@dataclass(frozen=True)
class ExecutableRule(Rule):
    """Rule of the form `executable(atom, set)`."""

    action: Atom
    conditions: SetExpr


@dataclass(frozen=True)
class InitiallyRule(Rule):
    """Rule of the form `initially(atom)`."""

    fact: Atom


@dataclass(frozen=True)
class DeterminesRule(Rule):
    """Rule of the form `determines(atom, set)`."""

    action: Atom
    fluents: SetExpr


@dataclass(frozen=True)
class OneofRule(Rule):
    """Rule of the form `oneof(set)`."""

    options: SetExpr
