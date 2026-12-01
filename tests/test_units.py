from collections.abc import Mapping
from copy import deepcopy

import mathspec
import pytest

from mathspec_sidecar_oeo.units import UnitIssue, UnitReport, check_units
from tests.conftest import SPECS

BASE: dict[str, dict[str, object]] = {
    'dimensions': {'t': {'dtype': 'int', 'ordered': True}, 'g': {'dtype': 'str'}, 'h': {'dtype': 'str'}},
    'relations': {'h_g': {'key': 'h', 'values': 'g'}},
    'parameters': {
        'p_nom': {'dims': ['g']},
        'p_kw': {'dims': ['g']},
        'cost': {'dims': ['g']},
        'demand': {'dims': ['t']},
        'energy': {'dims': ['g']},
        'duration': {'dims': []},
        'rate': {'dims': []},
        'years': {'dims': ['t']},
        'other': {'dims': []},
    },
    'variables': {'p': {'dims': ['t', 'g'], 'bounds': {'lower': 0, 'upper': 'p_nom'}}},
    'given': {'expressions': {'total': {'dims': []}}},
    'constraints': {'balance': {'dims': ['t'], 'expression': 'sum(p, over=g) == demand'}},
    'expressions': {'running': {'expression': 'sum(p * cost)', 'adds_to': 'total'}},
    'objective': {'sense': 'minimize', 'expression': 'total'},
}

UNITS = {
    'p': 'MW',
    'p_nom': 'MW',
    'p_kw': 'kW',
    'cost': 'EUR/MWh',
    'demand': 'MW',
    'energy': 'MWh',
    'duration': 'h',
    'rate': '1',
    'years': '1',
    'total': 'EUR/h',
}

PIECEWISE = {
    'dimensions': {'bp': {'dtype': 'int', 'ordered': True}},
    'parameters': {'bp_x': {'dims': ['g', 'bp']}, 'bp_y': {'dims': ['g', 'bp']}},
    'variables': {'c': {'dims': ['t', 'g'], 'bounds': {'lower': 0}}},
    'piecewise': {
        'curve': {
            'along': 'bp',
            'dims': ['t', 'g'],
            'links': {'p': ['p', 'bp_x'], 'c': ['c', 'bp_y']},
            'method': 'sos2',
        }
    },
}

CASES = {
    'dims': ['g'],
    'cases': {'big': {'when': 'p_nom > 1', 'expression': 'p_nom'}},
    'otherwise': 0,
}


def report(units: Mapping[str, str | None] | None = None, **sections: dict[str, object]) -> UnitReport:
    spec = deepcopy(BASE)
    for section, entries in sections.items():
        spec.setdefault(section, {}).update(entries)
    merged = {**UNITS, **(units or {})}
    program = mathspec.to_spec(spec).program
    return check_units(program, {name: unit for name, unit in merged.items() if unit is not None})


def test_base_spec_passes() -> None:
    assert report() == UnitReport(
        checked=(
            'adds_to total from running',
            'bound lower of p',
            'bound upper of p',
            'constraint balance',
            'expression running',
            'objective',
        ),
        unchecked=(),
        issues=(),
        objective='EUR / hour',
    )


@pytest.mark.parametrize(
    ('expression', 'unit'),
    [
        pytest.param('p_nom', 'MW', id='parameter'),
        pytest.param('p', 'MW', id='variable'),
        pytest.param('2 * p_nom', 'MW', id='constant-times-unit'),
        pytest.param('p_nom + 1', 'MW', id='constant-plus-unit'),
        pytest.param('-p', 'MW', id='negate'),
        pytest.param('sum(p, over=t)', 'MW', id='sum'),
        pytest.param('at(p_nom, by=h_g[g])', 'MW', id='join'),
        pytest.param('shift(p, along=t, offset=1, edge=0)', 'MW', id='translate-fill'),
        pytest.param("shift(p, along=t, offset=1, edge='wrap')", 'MW', id='translate-wrap'),
        pytest.param('sum_back(p, along=t, window=2)', 'MW', id='window-sum'),
        pytest.param('energy + p_nom * duration', 'MWh', id='mwh-agrees-with-mw-times-h'),
        pytest.param('p * cost', 'EUR/h', id='multiply'),
        pytest.param('energy / duration', 'MW', id='divide'),
        pytest.param('1 / duration', '1/h', id='constant-over-unit'),
        pytest.param('p_nom ** 2', 'MW**2', id='power-constant'),
        pytest.param('p_nom ** -1', '1/MW', id='power-negative'),
        pytest.param('p_nom ** (1/2)', 'MW**0.5', id='power-fraction'),
        pytest.param('p_nom ** (2*3)', 'MW**6', id='power-product'),
        pytest.param('(1 + rate) ** years', '1', id='power-dimensionless-base'),
        pytest.param(CASES, 'MW', id='cases'),
        pytest.param('2 * running', 'EUR/h', id='expression-reference'),
    ],
)
def test_node_unit(expression: str | dict[str, object], unit: str) -> None:
    passing = report({'e': unit}, expressions={'e': expression})
    failing = report({'e': 'GBP'}, expressions={'e': expression})
    assert 'expression e' in passing.checked
    assert passing.issues == ()
    assert [issue.where for issue in failing.issues] == ['expression e']


@pytest.mark.parametrize(
    ('units', 'sections', 'where', 'fragment'),
    [
        pytest.param({}, {'expressions': {'e': 'p_nom + p_kw'}}, 'expression e', 'terms', id='mw-plus-kw'),
        pytest.param(
            {},
            {'expressions': {'e': {**CASES, 'otherwise': 'energy'}}},
            'expression e',
            'regions',
            id='cases-disagree',
        ),
        pytest.param(
            {}, {'expressions': {'e': 'p_nom ** years'}}, 'expression e', 'base must be dimensionless', id='power-base'
        ),
        pytest.param(
            {},
            {'expressions': {'e': 'rate ** p_nom'}},
            'expression e',
            'exponent must be dimensionless, not megawatt',
            id='power-exponent',
        ),
        pytest.param({'e': 'kW'}, {'expressions': {'e': 'p'}}, 'expression e', 'declared', id='declared'),
        pytest.param({'p_nom': 'kW'}, {}, 'bound upper of p', 'bound', id='bound'),
        pytest.param({'demand': 'kW'}, {}, 'constraint balance', 'lhs and rhs', id='constraint'),
        pytest.param(
            {},
            {'constraints': {'c': {'dims': ['g'], 'expression': 'sum(p, over=t) <= p_nom + p_kw'}}},
            'constraint c',
            'terms',
            id='constraint-inner-add',
        ),
        pytest.param({'total': 'EUR'}, {}, 'adds_to total from running', 'target', id='adds-to'),
        pytest.param(
            {},
            {
                'expressions': {'e': 'p_nom + p_kw', 'f': '2 * e'},
                'constraints': {'c': {'dims': ['g'], 'expression': 'sum(p, over=t) <= e'}},
            },
            'expression e',
            'terms',
            id='faulty-expression-reported-once',
        ),
    ],
)
def test_issue(units: dict[str, str], sections: dict[str, dict[str, object]], where: str, fragment: str) -> None:
    result = report(units, **sections)
    assert [issue.where for issue in result.issues] == [where]
    assert fragment in result.issues[0].message
    assert where in result.checked


@pytest.mark.parametrize(
    ('units', 'sections', 'where'),
    [
        pytest.param({}, {'expressions': {'e': 'dual(balance)'}}, 'expression e', id='dual'),
        pytest.param({}, {'expressions': {'e': 'p_nom * other + p_kw'}}, 'expression e', id='unknown-propagates'),
        pytest.param({}, {'expressions': {'e': 'other ** 2'}}, 'expression e', id='power-unknown-base'),
        pytest.param({'p': None}, {}, 'bound upper of p', id='unannotated-variable'),
        pytest.param({'demand': None}, {}, 'constraint balance', id='unannotated-parameter'),
        pytest.param({'total': None}, {}, 'adds_to total from running', id='unannotated-target'),
        pytest.param(
            {},
            {
                'expressions': {'e': 'p_nom * other'},
                'constraints': {'c': {'dims': ['g'], 'expression': 'sum(p, over=t) <= e'}},
            },
            'constraint c',
            id='unknown-through-reference',
        ),
        pytest.param({}, PIECEWISE, 'piecewise curve', id='piecewise'),
        pytest.param({}, {'sos': {'s': {'variable': 'p', 'along': 'g', 'type': 1}}}, 'sos s', id='sos'),
        pytest.param(
            {},
            {'parameters': {'q': {'dims': ['g'], 'where': 'p_nom > energy / duration'}}},
            'where of parameter q',
            id='where',
        ),
        pytest.param(
            {}, {'assumptions': {'a': {'holds': 'p_nom >= energy'}}}, 'holds of assumption a', id='assumption-holds'
        ),
        pytest.param(
            {},
            {'assumptions': {'a': {'holds': 'p_nom >= 0', 'where': 'p_nom > energy / duration'}}},
            'where of assumption a',
            id='assumption-where',
        ),
        pytest.param({}, {'conditions': {'c': {'condition': 'p_nom > energy'}}}, 'condition c', id='condition'),
    ],
)
def test_unchecked(units: dict[str, str | None], sections: dict[str, dict[str, object]], where: str) -> None:
    result = report(units, **sections)
    assert where in result.unchecked
    assert where not in result.checked
    assert result.issues == ()


def test_declared_unit_stands_in_for_unknown_body() -> None:
    result = report(
        {'f': 'EUR/MWh', 'e': 'EUR/h'},
        expressions={'f': 'dual(balance)', 'e': 'f * demand'},
    )
    assert 'expression f' in result.unchecked
    assert 'expression e' in result.checked
    assert result.issues == ()


@pytest.mark.parametrize(
    ('units', 'objective', 'expected'),
    [
        pytest.param({}, 'total', 'EUR / hour', id='given'),
        pytest.param({}, 'sum(p * cost)', 'EUR * megawatt / megawatt_hour', id='product'),
        pytest.param({'total': None}, 'total', None, id='unknown'),
    ],
)
def test_objective(units: dict[str, str | None], objective: str, expected: str | None) -> None:
    assert report(units, objective={'expression': objective}).objective == expected


LIBRARY_GENERATOR = {
    'Generator_p': 'MW',
    'Generator_p_nom': 'MW',
    'Generator_marginal_cost': 'EUR/MWh',
    'Port_p': 'MW',
    'total_cost': 'EUR/h',
}

TIMES_CAPACITY = {
    'ncap': 'GW',
    'cap': 'GW',
    'ncap_pasti': 'GW',
    'coef_cpt': '1',
    'act': 'PJ/a',
    'coef_af_up': '1',
    'prc_capact': 'PJ/(GW*a)',
    'g_yrfr': '1',
    'obj_icost': 'EUR/GW',
    'obj_acost': 'EUR*a/PJ',
}


@pytest.mark.parametrize(
    ('name', 'units', 'issues', 'objective'),
    [
        pytest.param('library_generator', LIBRARY_GENERATOR, (), None, id='generator'),
        pytest.param(
            'library_generator',
            {**LIBRARY_GENERATOR, 'total_cost': 'EUR'},
            (
                UnitIssue(
                    'adds_to total_cost from Generator_cost',
                    'term and target units disagree: EUR * megawatt / megawatt_hour vs EUR',
                ),
            ),
            None,
            id='generator-cost-per-snapshot',
        ),
        pytest.param('times_capacity', TIMES_CAPACITY, (), 'EUR', id='times'),
        pytest.param(
            'times_capacity',
            {**TIMES_CAPACITY, 'obj_acost': 'EUR/PJ'},
            (UnitIssue('objective', 'terms disagree: EUR vs EUR / year'),),
            None,
            id='times-activity-cost-per-year',
        ),
        pytest.param(
            'times_capacity',
            {**TIMES_CAPACITY, 'act': 'PJ'},
            (
                UnitIssue('constraint eq_capact_up', 'lhs and rhs units disagree: petajoule vs petajoule / year'),
                UnitIssue('objective', 'terms disagree: EUR vs EUR * year'),
            ),
            None,
            id='times-activity-without-year',
        ),
    ],
)
def test_vendored_spec(name: str, units: dict[str, str], issues: tuple[UnitIssue, ...], objective: str | None) -> None:
    result = check_units(mathspec.to_spec(SPECS / f'{name}.yaml').program, units)
    assert result.issues == issues
    assert result.unchecked == ()
    assert result.objective == objective
