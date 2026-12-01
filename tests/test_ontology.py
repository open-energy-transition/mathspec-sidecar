import shutil
import urllib.request
from pathlib import Path

import pytest

from mathspec_sidecar_oeo.ontology import OEO_NAMESPACE, Ontology, OntologyError, compact, expand
from tests.conftest import MINI


def test_from_file_reads_version_labels_and_deprecations(ontology: Ontology) -> None:
    assert ontology.version == '2.14.0'
    assert ontology.label(expand('oeo:OEO_00010257')) == 'power capacity'
    assert ontology.deprecated == {expand('oeo:OEO_00140012')}
    assert all(iri.startswith(OEO_NAMESPACE) for iri in ontology.labels)


@pytest.mark.parametrize(
    ('curie', 'exists', 'deprecated'),
    [('oeo:OEO_00000333', True, False), ('oeo:OEO_00140012', True, True), ('oeo:OEO_99999999', False, False)],
)
def test_exists_and_deprecated(ontology: Ontology, curie: str, exists: bool, deprecated: bool) -> None:
    iri = expand(curie)
    assert (ontology.exists(iri), ontology.is_deprecated(iri)) == (exists, deprecated)


def test_label_of_unknown_iri_fails(ontology: Ontology) -> None:
    with pytest.raises(OntologyError, match='oeo:OEO_99999999 is not in OEO 2.14.0'):
        ontology.label(expand('oeo:OEO_99999999'))


def test_expand_and_compact_are_inverse() -> None:
    iri = expand('oeo:OEO_00010257')
    assert iri == 'https://openenergyplatform.org/ontology/oeo/OEO_00010257'
    assert compact(iri) == 'oeo:OEO_00010257'


@pytest.mark.parametrize('curie', ['OEO_00010257', 'obo:BFO_0000001', 'oeo:', f'{OEO_NAMESPACE}OEO_00010257'])
def test_expand_refuses_anything_but_an_oeo_curie(curie: str) -> None:
    with pytest.raises(OntologyError, match='is not an oeo: CURIE'):
        expand(curie)


def test_compact_refuses_foreign_iri() -> None:
    with pytest.raises(OntologyError, match='is not in the OEO namespace'):
        compact('http://purl.obolibrary.org/obo/BFO_0000001')


def test_from_file_requires_a_version_iri(tmp_path: Path) -> None:
    path = tmp_path / 'unversioned.owl'
    path.write_text(MINI.read_text().replace('releases/2.14.0/', ''))
    with pytest.raises(OntologyError, match='expected one owl:versionIRI'):
        Ontology.from_file(path)


@pytest.fixture
def downloads(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    urls: list[str] = []

    def retrieve(url: str, path: Path) -> None:
        urls.append(url)
        shutil.copy(MINI, path)

    monkeypatch.setattr(urllib.request, 'urlretrieve', retrieve)
    return urls


def test_load_downloads_once_then_reads_the_cache(tmp_path: Path, downloads: list[str]) -> None:
    assert [Ontology.load('2.14.0', tmp_path).version for _ in range(2)] == ['2.14.0', '2.14.0']
    assert downloads == ['https://github.com/OpenEnergyPlatform/ontology/releases/download/v2.14.0/oeo-full.owl']
    assert sorted(path.name for path in tmp_path.iterdir()) == ['oeo-full-2.14.0.owl']


def test_load_refuses_a_download_of_another_release(tmp_path: Path, downloads: list[str]) -> None:
    with pytest.raises(OntologyError, match='holds OEO 2.14.0, not the requested 2.13.0'):
        Ontology.load('2.13.0', tmp_path)
    assert len(downloads) == 1


@pytest.mark.network
def test_load_downloads_the_pinned_release(tmp_path: Path) -> None:
    ontology = Ontology.load('2.14.0', tmp_path)
    assert ontology.version == '2.14.0'
    assert ontology.label(expand('oeo:OEO_00040008')) == 'marginal cost'
    assert (tmp_path / 'oeo-full-2.14.0.owl').exists()
