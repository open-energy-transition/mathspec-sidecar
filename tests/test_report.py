import mathspec
import pytest
from mathspec.program import Program

from mathspec_sidecar_oeo.ontology import Ontology
from mathspec_sidecar_oeo.report import comparison_table, coverage_table, unit_report_markdown
from mathspec_sidecar_oeo.sidecar import Sidecar
from mathspec_sidecar_oeo.units import UnitIssue, UnitReport
from tests.conftest import FIXTURES, SPECS

NAMES = ('library_generator', 'times_capacity')


@pytest.fixture(scope='module')
def pairs(ontology: Ontology) -> dict[str, tuple[Program, Sidecar]]:
    loaded = {}
    for name in NAMES:
        program = mathspec.to_spec(SPECS / f'{name}.yaml').program
        loaded[name] = program, Sidecar.load(FIXTURES / f'sidecar_{name}.yaml').checked_against(program, ontology)
    return loaded


@pytest.mark.parametrize(
    ('name', 'line'),
    [
        ('library_generator', 'OEO 2.14.0, mathspec 0.5.0a1.'),
        (
            'library_generator',
            '| `Generator_p_nom` | parameter | `oeo:OEO_00010257` | power capacity | exact | MW |  |',
        ),
        ('library_generator', '| `Port_p` | given variable |  |  | not reviewed | MW |  |'),
        ('library_generator', '| `snapshot` | dimension |  |  | not reviewed |  |  |'),
        ('library_generator', '| `Generator_cost` | expression |  |  | not reviewed |  |  |'),
        (
            'library_generator',
            '| `Generator_injection` | constraint |  |  | none |  | a wiring row with no physical counterpart |',
        ),
        (
            'library_generator',
            'Non-given parameters and variables: exact or close 2 of 3, broad 1 of 3, none 0 of 3, not reviewed 0 of 3.',
        ),
        ('times_capacity', '| `prc_capact` | parameter |  |  | none | PJ/GW/a | capacity \\| activity conversion |'),
        ('times_capacity', '| `rtp_vintyr` | relation |  |  | none |  | index bookkeeping |'),
        (
            'times_capacity',
            'Non-given parameters and variables: exact or close 2 of 10, broad 3 of 10, none 1 of 10, not reviewed 4 of 10.',
        ),
    ],
)
def test_coverage_table(pairs: dict[str, tuple[Program, Sidecar]], ontology: Ontology, name: str, line: str) -> None:
    assert line in coverage_table(*pairs[name], ontology).splitlines()


def test_coverage_table_skips_unannotated_relations_and_constraints(
    pairs: dict[str, tuple[Program, Sidecar]], ontology: Ontology
) -> None:
    table = coverage_table(*pairs['times_capacity'], ontology)
    assert '`prc_ts`' not in table
    assert '`eq_cpt`' not in table


def test_comparison_table(pairs: dict[str, tuple[Program, Sidecar]], ontology: Ontology) -> None:
    columns = [(name, *pairs[name]) for name in NAMES]
    assert comparison_table(columns, ontology).splitlines() == [
        '| OEO label | OEO CURIE | library_generator | times_capacity |',
        '| --- | --- | --- | --- |',
        '| investment cost | `oeo:OEO_00020167` |  | `obj_icost` (parameter, MEUR/GW, broad) |',
        (
            '| marginal cost | `oeo:OEO_00040008` | `Generator_marginal_cost` (parameter, EUR/MWh, exact) '
            '| `obj_acost` (parameter, MEUR*a/PJ, close) |'
        ),
        '| power | `oeo:OEO_00000333` | `Generator_p` (variable, MW, broad) | `act` (variable, PJ/a, broad) |',
        (
            '| power capacity | `oeo:OEO_00010257` | `Generator_p_nom` (parameter, MW, exact) '
            '| `cap` (variable, GW, close)<br>`ncap` (variable, GW, broad) |'
        ),
    ]


@pytest.mark.parametrize(
    ('report', 'expected'),
    [
        pytest.param(
            UnitReport(checked=(), unchecked=(), issues=(), objective=None),
            '**Objective unit:** none or unknown\n\n**Issues (0)**\n\nNone.\n\n'
            '**Checked (0)**\n\nNone.\n\n**Unchecked (0)**\n\nNone.',
            id='empty',
        ),
        pytest.param(
            UnitReport(
                checked=('constraint c', 'objective'),
                unchecked=('sos s',),
                issues=(UnitIssue('constraint c', 'lhs and rhs units disagree: MW vs MWh'),),
                objective='EUR',
            ),
            '**Objective unit:** `EUR`\n\n**Issues (1)**\n\n'
            '| Where | Message |\n| --- | --- |\n| constraint c | lhs and rhs units disagree: MW vs MWh |\n\n'
            '**Checked (2)**\n\n- `constraint c`\n- `objective`\n\n**Unchecked (1)**\n\n- `sos s`',
            id='full',
        ),
    ],
)
def test_unit_report_markdown(report: UnitReport, expected: str) -> None:
    assert unit_report_markdown(report) == expected
