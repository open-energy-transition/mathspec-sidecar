import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Self

from rdflib import OWL, RDFS, Graph, Literal

__all__ = ['DEFAULT_CACHE', 'OEO_NAMESPACE', 'Ontology', 'OntologyError', 'compact', 'expand']

OEO_NAMESPACE = 'https://openenergyplatform.org/ontology/oeo/'
DEFAULT_CACHE: Path = Path.home() / '.cache' / 'mathspec-sidecar-oeo'
_RELEASE_URL = 'https://github.com/OpenEnergyPlatform/ontology/releases/download/v{version}/oeo-full.owl'
_CURIE = re.compile(r'oeo:([\w/-]+)')
_RELEASE = re.compile(r'/releases/([^/]+)/')


class OntologyError(Exception):
    pass


def expand(curie: str) -> str:
    match = _CURIE.fullmatch(curie)
    if match is None:
        raise OntologyError(f"{curie!r} is not an oeo: CURIE like 'oeo:OEO_00010257'.")
    return OEO_NAMESPACE + match[1]


def compact(iri: str) -> str:
    if not iri.startswith(OEO_NAMESPACE):
        raise OntologyError(f'{iri!r} is not in the OEO namespace {OEO_NAMESPACE}.')
    return 'oeo:' + iri.removeprefix(OEO_NAMESPACE)


@dataclass(frozen=True)
class Ontology:
    version: str
    labels: MappingProxyType[str, str]
    deprecated: frozenset[str]

    @classmethod
    def from_file(cls, path: Path) -> Self:
        graph = Graph().parse(path)
        version_iris = [str(o) for o in graph.objects(None, OWL.versionIRI)]
        versions = {m[1] for m in map(_RELEASE.search, version_iris) if m is not None}
        if len(versions) != 1:
            raise OntologyError(f'{path}: expected one owl:versionIRI with /releases/<version>/, got {version_iris}.')
        labels: dict[str, str] = {}
        for subject, label in sorted(graph.subject_objects(RDFS.label)):
            labels.setdefault(str(subject), str(label))
        deprecated = {
            str(subject)
            for subject, flag in graph.subject_objects(OWL.deprecated)
            if isinstance(flag, Literal) and str(flag).lower() == 'true'
        }
        return cls(
            version=versions.pop(),
            labels=MappingProxyType({iri: label for iri, label in labels.items() if iri.startswith(OEO_NAMESPACE)}),
            deprecated=frozenset(iri for iri in deprecated if iri.startswith(OEO_NAMESPACE)),
        )

    @classmethod
    def load(cls, version: str, cache_dir: Path | None = None) -> Self:
        cache_dir = DEFAULT_CACHE if cache_dir is None else cache_dir
        path = cache_dir / f'oeo-full-{version}.owl'
        if not path.exists():
            cache_dir.mkdir(parents=True, exist_ok=True)
            partial = path.with_suffix('.part')
            urllib.request.urlretrieve(_RELEASE_URL.format(version=version), partial)
            partial.replace(path)
        ontology = cls.from_file(path)
        if ontology.version != version:
            raise OntologyError(f'{path}: holds OEO {ontology.version}, not the requested {version}.')
        return ontology

    def exists(self, iri: str) -> bool:
        return iri in self.labels

    def is_deprecated(self, iri: str) -> bool:
        return iri in self.deprecated

    def label(self, iri: str) -> str:
        if iri not in self.labels:
            raise OntologyError(f'{compact(iri)} is not in OEO {self.version}.')
        return self.labels[iri]
