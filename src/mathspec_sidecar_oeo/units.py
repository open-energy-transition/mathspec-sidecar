import math
import operator
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import assert_never

import pint
from mathspec.program import (
    Add,
    Cases,
    Constant,
    Divide,
    Dual,
    Expression,
    ExpressionComparison,
    ExpressionReference,
    Join,
    Mask,
    Multiply,
    Negate,
    ParameterReference,
    Power,
    Program,
    Sum,
    Translate,
    VariableReference,
    WindowSum,
)

__all__ = ['REGISTRY', 'UnitIssue', 'UnitReport', 'check_units', 'parse_unit']


def _registry() -> pint.UnitRegistry:
    registry = pint.UnitRegistry()
    for code in ('EUR', 'USD', 'GBP'):
        registry.define(f'{code} = [currency_{code}]')
    return registry


REGISTRY = _registry()
_DIMENSIONLESS = REGISTRY.parse_units('')


def parse_unit(text: str) -> pint.Unit:
    return REGISTRY.parse_units(text)


class _Mark(Enum):
    WILDCARD = 'wildcard'
    UNKNOWN = 'unknown'


type _Outcome = pint.Unit | _Mark


@dataclass(frozen=True)
class UnitIssue:
    where: str
    message: str


@dataclass(frozen=True)
class UnitReport:
    checked: tuple[str, ...]
    unchecked: tuple[str, ...]
    issues: tuple[UnitIssue, ...]
    objective: str | None


def _agree(left: pint.Unit, right: pint.Unit) -> bool:
    if left.dimensionality != right.dimensionality:
        return False
    return math.isclose(REGISTRY.Quantity(1, left).to(right).magnitude, 1, rel_tol=1e-12)


def _as_unit(outcome: _Outcome) -> pint.Unit:
    return _DIMENSIONLESS if isinstance(outcome, _Mark) else outcome


def _constant(node: Expression) -> float | None:
    fold: Callable[[float, float], float]
    match node:
        case Constant(value=value):
            return value
        case Negate(operand=operand):
            value = _constant(operand)
            return None if value is None else -value
        case Add(left=left, right=right):
            fold = operator.add
        case Multiply(left=left, right=right):
            fold = operator.mul
        case Divide(numerator=left, divisor=right):
            fold = operator.truediv
        case Power(base=left, exponent=right):
            fold = operator.pow
        case _:
            return None
    left_value, right_value = _constant(left), _constant(right)
    return None if left_value is None or right_value is None else fold(left_value, right_value)


@dataclass
class _Checker:
    program: Program
    units: Mapping[str, pint.Unit]
    issues: list[UnitIssue] = field(default_factory=list)
    roots: dict[str, _Outcome] = field(default_factory=dict)
    named: dict[str, _Outcome] = field(default_factory=dict)

    def issue(self, where: str, message: str) -> _Mark:
        self.issues.append(UnitIssue(where, message))
        return _Mark.UNKNOWN

    def same(self, where: str, what: str, *outcomes: _Outcome) -> _Outcome:
        if any(outcome is _Mark.UNKNOWN for outcome in outcomes):
            return _Mark.UNKNOWN
        known = [outcome for outcome in outcomes if not isinstance(outcome, _Mark)]
        if not known:
            return _Mark.WILDCARD
        for other in known[1:]:
            if not _agree(known[0], other):
                return self.issue(where, f'{what} disagree: {known[0]} vs {other}')
        return known[0]

    def combine(self, left: _Outcome, right: _Outcome, op: Callable[[pint.Unit, pint.Unit], pint.Unit]) -> _Outcome:
        if left is _Mark.UNKNOWN or right is _Mark.UNKNOWN:
            return _Mark.UNKNOWN
        if left is _Mark.WILDCARD and right is _Mark.WILDCARD:
            return _Mark.WILDCARD
        return op(_as_unit(left), _as_unit(right))

    def power(self, node: Power, where: str) -> _Outcome:
        base = self.unit_of(node.base, where)
        constant = _constant(node.exponent)
        if constant is not None:
            return base if isinstance(base, _Mark) else base**constant
        exponent = self.unit_of(node.exponent, where)
        if base is _Mark.UNKNOWN or exponent is _Mark.UNKNOWN:
            return _Mark.UNKNOWN
        if not isinstance(exponent, _Mark) and not _agree(exponent, _DIMENSIONLESS):
            return self.issue(where, f'exponent must be dimensionless, not {exponent}')
        if not isinstance(base, _Mark) and not base.dimensionless:
            return self.issue(where, f'exponent is not a constant, so the base must be dimensionless, not {base}')
        return base

    def unit_of(self, node: Expression, where: str) -> _Outcome:
        match node:
            case Constant():
                return _Mark.WILDCARD
            case ParameterReference(name=name) | VariableReference(name=name):
                return self.units.get(name, _Mark.UNKNOWN)
            case Dual():
                return _Mark.UNKNOWN
            case (
                Negate(operand=operand)
                | Sum(operand=operand)
                | Join(operand=operand)
                | Translate(operand=operand)
                | WindowSum(operand=operand)
            ):
                return self.unit_of(operand, where)
            case Add(left=left, right=right):
                return self.same(where, 'terms', self.unit_of(left, where), self.unit_of(right, where))
            case Multiply(left=left, right=right):
                return self.combine(self.unit_of(left, where), self.unit_of(right, where), operator.mul)
            case Divide(numerator=numerator, divisor=divisor):
                return self.combine(self.unit_of(numerator, where), self.unit_of(divisor, where), operator.truediv)
            case Power():
                return self.power(node, where)
            case Cases(regions=regions):
                return self.same(where, 'regions', *(self.unit_of(region.value, where) for region in regions))
            case ExpressionReference(name=name):
                return self.expression(name)
            case _:
                assert_never(node)

    def expression(self, name: str) -> _Outcome:
        if name not in self.named:
            where = f'expression {name}'
            computed = self.unit_of(self.program.expressions[name].expression, where)
            declared = self.units.get(name)
            if declared is None:
                self.roots[where] = computed
            else:
                self.root(where, 'computed and declared units', computed, declared)
            self.named[name] = declared if computed is _Mark.UNKNOWN and declared is not None else self.roots[where]
        return self.named[name]

    def root(self, where: str, what: str, left: _Outcome, right: _Outcome) -> None:
        self.roots[where] = self.same(where, what, left, right)

    def report(self) -> UnitReport:
        program = self.program
        for name, variable in program.variables.items():
            for side, bound in (('lower', variable.lower), ('upper', variable.upper)):
                if bound is not None:
                    where = f'bound {side} of {name}'
                    unit = self.units.get(name, _Mark.UNKNOWN)
                    self.root(where, 'bound and variable units', self.unit_of(bound, where), unit)
        for name, constraint in program.constraints.items():
            where = f'constraint {name}'
            self.root(
                where, 'lhs and rhs units', self.unit_of(constraint.lhs, where), self.unit_of(constraint.rhs, where)
            )
        for name, entry in program.expressions.items():
            self.expression(name)
            if entry.adds_to is not None:
                where = f'adds_to {entry.adds_to} from {name}'
                self.root(
                    where, 'term and target units', self.named[name], self.units.get(entry.adds_to, _Mark.UNKNOWN)
                )
        objective = None
        if program.objective is not None:
            outcome = self.unit_of(program.objective.expression, 'objective')
            self.roots['objective'] = outcome
            objective = None if isinstance(outcome, _Mark) else str(outcome)
        flagged = {issue.where for issue in self.issues}
        checked = {where for where, outcome in self.roots.items() if outcome is not _Mark.UNKNOWN} | flagged
        skipped = {
            *(f'piecewise {name}' for name in program.piecewise),
            *(f'sos {name}' for name in program.sos),
            *(where for where, mask in _masks(program) if _compares_quantities(mask)),
        }
        return UnitReport(
            checked=tuple(sorted(checked)),
            unchecked=tuple(sorted((self.roots.keys() - checked) | skipped)),
            issues=tuple(sorted(self.issues, key=lambda issue: (issue.where, issue.message))),
            objective=objective,
        )


def _masks(program: Program) -> list[tuple[str, Mask]]:
    entries = (
        ('parameter', program.parameters),
        ('variable', program.variables),
        ('constraint', program.constraints),
    )
    wheres = [
        (f'where of {kind} {name}', entry.where)
        for kind, group in entries
        for name, entry in group.items()
        if entry.where is not None
    ]
    assumptions = [
        (f'{part} of assumption {name}', mask)
        for name, assumption in program.assumptions.items()
        for part, mask in (('holds', assumption.holds), ('where', assumption.where))
        if mask is not None
    ]
    conditions = [(f'condition {name}', condition.condition) for name, condition in program.conditions.items()]
    return [*wheres, *assumptions, *conditions]


def _compares_quantities(mask: Mask) -> bool:
    return any(isinstance(atom, ExpressionComparison) for atom in mask.atoms)


def check_units(program: Program, units: Mapping[str, str]) -> UnitReport:
    return _Checker(program, {name: parse_unit(text) for name, text in units.items()}).report()
