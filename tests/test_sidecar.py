import re
from collections.abc import Callable, Mapping
from pathlib import Path

import mathspec
import pytest
import yaml
from mathspec.program import Program

from mathspec_sidecar_oeo.ontology import Ontology, expand
from mathspec_sidecar_oeo.sidecar import Entry, Sidecar, SidecarError
from tests.conftest import FIXTURES, SPECS

GOOD_PATH = FIXTURES / 'sidecar_library_generator.yaml'
GOOD: dict[str, object] = yaml.safe_load(GOOD_PATH.read_text())


@pytest.fixture(scope='module')
def program() -> Program:
    return mathspec.to_spec(SPECS / 'library_generator.yaml').program


def changed(**sections: object) -> dict[str, object]:
    return {**GOOD, **sections}


def named(**entries: object) -> dict[str, object]:
    return changed(names={**GOOD['names'], **entries})


EXACT = {'about': 'oeo:OEO_00010257', 'match': 'exact'}


@pytest.mark.parametrize(
    ('raw', 'fragment'),
    [
        pytest.param(changed(symbols={}), "unknown section(s) ['symbols']", id='section-unknown'),
        pytest.param(
            {k: v for k, v in GOOD.items() if k != 'oeo_version'}, "'oeo_version:' is missing", id='oeo-missing'
        ),
        pytest.param(
            {k: v for k, v in GOOD.items() if k != 'mathspec_version'},
            "'mathspec_version:' is missing",
            id='ms-missing',
        ),
        pytest.param(changed(oeo_version=2.14), 'oeo_version: must be a string, got float', id='version-float'),
        pytest.param(changed(names=['Generator_p']), 'names: must be a mapping', id='section-list'),
        pytest.param(named(Generator_p='MW'), 'names.Generator_p: must be a mapping', id='entry-scalar'),
        pytest.param(named(Generator_p={'units': 'MW'}), "names.Generator_p: unknown key(s) ['units']", id='entry-key'),
        pytest.param(
            named(Generator_p={'unit': 1}), 'names.Generator_p: unit: must be a string, got int', id='entry-type'
        ),
        pytest.param(named(Generator_p={**EXACT, 'match': 'related'}), "unknown match 'related'", id='match-value'),
        pytest.param(named(Generator_p={'about': 'oeo:OEO_00000333'}), "'about:' needs 'match:'", id='about-no-match'),
        pytest.param(named(Generator_p={**EXACT, 'match': 'none'}), "'match: none' forbids 'about:'", id='none-about'),
        pytest.param(named(Generator_p={'match': 'close'}), "'match: close' needs 'about:'", id='match-no-about'),
        pytest.param(named(Generator_p={**EXACT, 'about': 'OEO_00010257'}), 'is not an oeo: CURIE', id='about-curie'),
        pytest.param(named(Generator_p={'unit': 'furlongz'}), "unit 'furlongz' does not parse", id='unit-parse'),
        pytest.param(
            changed(oeo_version='2.13.0'), 'oeo_version 2.13.0 does not match the loaded OEO 2.14.0', id='oeo'
        ),
        pytest.param(changed(mathspec_version='0.4.0'), 'mathspec_version 0.4.0 does not match', id='mathspec'),
        pytest.param(
            named(Generator_pnom={}),
            "names.Generator_pnom: is not declared by the spec. Did you mean 'Generator_p_nom'?",
            id='name-unknown',
        ),
        pytest.param(
            changed(dimensions={'snapshots': {}}),
            "dimensions.snapshots: is not declared by the spec. Did you mean 'snapshot'?",
            id='dimension-unknown',
        ),
        pytest.param(
            named(Generator_p={**EXACT, 'about': 'oeo:OEO_99999999'}),
            'names.Generator_p: about oeo:OEO_99999999 is not in OEO 2.14.0',
            id='about-missing',
        ),
        pytest.param(
            named(Generator_p={**EXACT, 'about': 'oeo:OEO_00140012'}),
            "about oeo:OEO_00140012 ('obsolete economic value') is deprecated",
            id='about-deprecated',
        ),
        pytest.param(
            named(Generator_injection={'unit': 'MW'}),
            "names.Generator_injection: 'unit:' is allowed on parameters, variables and expressions only",
            id='unit-constraint',
        ),
        pytest.param(
            changed(dimensions={'generator': {'unit': '1'}}),
            "dimensions.generator: 'unit:' is allowed on parameters",
            id='unit-dimension',
        ),
    ],
)
def test_bad_sidecar_is_refused(program: Program, ontology: Ontology, raw: object, fragment: str) -> None:
    with pytest.raises(SidecarError) as excinfo:
        Sidecar.load(raw).checked_against(program, ontology)
    assert fragment in str(excinfo.value)


@pytest.mark.parametrize(
    ('text', 'fragment'),
    [
        pytest.param('- Generator_p\n', 'sidecar: must be a mapping of sections, got list', id='list'),
        pytest.param(
            GOOD_PATH.read_text() + '  Generator_p: { unit: kW }\n',
            "sidecar: duplicate key 'Generator_p' on line 13.",
            id='duplicate-key',
        ),
    ],
)
def test_bad_file_is_refused(tmp_path: Path, text: str, fragment: str) -> None:
    path = tmp_path / 'sidecar.yaml'
    path.write_text(text)
    with pytest.raises(SidecarError, match=re.escape(fragment)):
        Sidecar.load(path)


@pytest.mark.parametrize(
    'raw',
    [
        pytest.param(named(Generator_p={'units': 'MW'}, Port_p={'unit': 'furlongz'}), id='load'),
        pytest.param(named(Generator_pnom={}, Generator_injection={'unit': 'MW'}), id='check'),
    ],
)
def test_every_error_is_reported_at_once(program: Program, ontology: Ontology, raw: object) -> None:
    with pytest.raises(SidecarError) as excinfo:
        Sidecar.load(raw).checked_against(program, ontology)
    lines = str(excinfo.value).splitlines()
    assert len(lines) == 2
    assert lines == sorted(lines)


@pytest.mark.parametrize('source', [GOOD_PATH, str(GOOD_PATH), GOOD])
def test_good_sidecar_passes(program: Program, ontology: Ontology, source: Path | str | dict[str, object]) -> None:
    sidecar = Sidecar.load(source).checked_against(program, ontology)
    assert sidecar.names['Generator_p_nom'] == Entry(about=expand('oeo:OEO_00010257'), match='exact', unit='MW')
    assert sidecar.dimensions['generator'].match == 'none'
    assert sidecar.units == {
        'Generator_p_nom': 'MW',
        'Generator_marginal_cost': 'EUR/MWh',
        'Generator_p': 'MW',
        'Port_p': 'MW',
        'total_cost': 'EUR/h',
    }


@pytest.mark.parametrize(
    'mapping',
    [
        pytest.param(lambda sidecar, ontology: sidecar.names, id='names'),
        pytest.param(lambda sidecar, ontology: sidecar.dimensions, id='dimensions'),
        pytest.param(lambda sidecar, ontology: ontology.labels, id='labels'),
    ],
)
def test_mappings_are_read_only(
    program: Program, ontology: Ontology, mapping: Callable[[Sidecar, Ontology], Mapping[str, object]]
) -> None:
    with pytest.raises(TypeError, match='does not support item assignment'):
        mapping(Sidecar.load(GOOD).checked_against(program, ontology), ontology)['Generator_p'] = Entry()
