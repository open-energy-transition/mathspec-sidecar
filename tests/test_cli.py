import shutil
from pathlib import Path

import pytest
import yaml

from mathspec_sidecar_oeo.__main__ import main
from mathspec_sidecar_oeo.sidecar import SidecarError
from tests.conftest import FIXTURES, MINI, SPECS

GENERATOR = SPECS / 'library_generator.yaml'
TIMES = SPECS / 'times_capacity.yaml'
GENERATOR_SIDECAR = FIXTURES / 'sidecar_library_generator.yaml'
TIMES_SIDECAR = FIXTURES / 'sidecar_times_capacity.yaml'
COST_PER_SNAPSHOT_SIDECAR = FIXTURES / 'sidecar_library_generator_cost_per_snapshot.yaml'


@pytest.fixture(autouse=True)
def cached_ontology(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    cache = tmp_path / 'cache'
    cache.mkdir()
    shutil.copy(MINI, cache / 'oeo-full-2.14.0.owl')
    monkeypatch.setattr('mathspec_sidecar_oeo.ontology.DEFAULT_CACHE', cache)


def sidecar_with(tmp_path: Path, **names: object) -> Path:
    raw = yaml.safe_load(GENERATOR_SIDECAR.read_text())
    path = tmp_path / 'sidecar.yaml'
    path.write_text(yaml.safe_dump({**raw, 'names': {**raw['names'], **names}}))
    return path


@pytest.mark.parametrize(
    ('spec', 'sidecar', 'code', 'fragment'),
    [
        pytest.param(GENERATOR, GENERATOR_SIDECAR, 0, '**Issues (0)**', id='generator'),
        pytest.param(TIMES, TIMES_SIDECAR, 0, '**Objective unit:** `megaEUR`', id='times'),
        pytest.param(
            GENERATOR,
            COST_PER_SNAPSHOT_SIDECAR,
            1,
            '| adds_to total_cost from Generator_cost | term and target units disagree:',
            id='unit-issue',
        ),
    ],
)
def test_check(capsys: pytest.CaptureFixture[str], spec: Path, sidecar: Path, code: int, fragment: str) -> None:
    assert main(['check', str(spec), str(sidecar)]) == code
    assert fragment in capsys.readouterr().out


def test_check_raises_a_sidecar_error(tmp_path: Path) -> None:
    sidecar = sidecar_with(tmp_path, Generator_pnom={'unit': 'MW'})
    with pytest.raises(SidecarError, match="Did you mean 'Generator_p_nom'"):
        main(['check', str(GENERATOR), str(sidecar)])


def test_coverage(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(['coverage', str(GENERATOR), str(GENERATOR_SIDECAR)]) == 0
    assert '| `Generator_p` | variable | `oeo:OEO_00000333` | power | broad | MW |  |' in capsys.readouterr().out


def test_compare(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(['compare', f'{GENERATOR}={GENERATOR_SIDECAR}', f'{TIMES}={TIMES_SIDECAR}']) == 0
    out = capsys.readouterr().out
    assert out.startswith('| OEO label | OEO CURIE | library_generator | times_capacity |')


@pytest.mark.parametrize('argv', [['compare', str(GENERATOR)], ['compare'], ['check', str(GENERATOR)], []])
def test_bad_arguments_exit_with_usage(argv: list[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(argv)
    assert excinfo.value.code == 2
