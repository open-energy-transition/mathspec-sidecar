from collections.abc import Hashable, Mapping
from dataclasses import dataclass
from pathlib import Path
from tokenize import TokenError
from types import MappingProxyType
from typing import Literal, Self, cast, get_args

import mathspec
import pint
import yaml
from mathspec.errors import did_you_mean
from mathspec.program import Program

from mathspec_sidecar_oeo.ontology import Ontology, OntologyError, compact, expand
from mathspec_sidecar_oeo.units import parse_unit

__all__ = ['VALUED_KINDS', 'Entry', 'Match', 'Sidecar', 'SidecarError', 'declared']

Match = Literal['exact', 'close', 'broad', 'none']
_MATCHES: tuple[str, ...] = get_args(Match)
_VERSIONS = ('oeo_version', 'mathspec_version')
_SECTIONS = ('dimensions', 'names')
_ENTRY_KEYS = ('about', 'match', 'unit', 'note')
VALUED_KINDS = frozenset(
    {'parameter', 'given parameter', 'variable', 'given variable', 'expression', 'given expression'}
)


class SidecarError(Exception):
    pass


def declared(program: Program) -> Mapping[str, str]:
    given = program.given
    groups = (
        ('dimension', program.dimensions),
        ('parameter', program.parameters),
        ('given parameter', given.parameters),
        ('variable', program.variables),
        ('given variable', given.variables),
        ('expression', program.expressions),
        ('given expression', given.expressions),
        ('relation', program.relations),
        ('condition', program.conditions),
        ('given condition', given.conditions),
        ('constraint', program.constraints),
        ('given constraint', given.constraints),
    )
    return MappingProxyType({name: kind for kind, group in groups for name in group})


class _UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Hashable, object]:
        seen: set[Hashable] = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise SidecarError(f'sidecar: duplicate key {key!r} on line {key_node.start_mark.line + 1}.')
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


@dataclass(frozen=True)
class Entry:
    about: str | None = None
    match: Match | None = None
    unit: str | None = None
    note: str | None = None


@dataclass(frozen=True)
class Sidecar:
    oeo_version: str
    mathspec_version: str
    dimensions: MappingProxyType[str, Entry]
    names: MappingProxyType[str, Entry]

    @classmethod
    def load(cls, source: str | Path | Mapping[str, object]) -> Self:
        raw = source if isinstance(source, Mapping) else yaml.load(Path(source).read_text(), _UniqueKeyLoader)
        if not isinstance(raw, Mapping):
            raise SidecarError(f'sidecar: must be a mapping of sections, got {type(raw).__name__}.')
        errors: list[str] = []
        unknown = set(raw) - {*_VERSIONS, *_SECTIONS}
        if unknown:
            errors.append(
                f'sidecar: unknown section(s) {sorted(unknown)}. Valid sections: {", ".join((*_VERSIONS, *_SECTIONS))}.'
            )
        versions = {key: _version(raw, key, errors) for key in _VERSIONS}
        sections = {key: _section(raw, key, errors) for key in _SECTIONS}
        if errors:
            raise SidecarError('\n'.join(sorted(errors)))
        return cls(
            oeo_version=versions['oeo_version'],
            mathspec_version=versions['mathspec_version'],
            dimensions=MappingProxyType(sections['dimensions']),
            names=MappingProxyType(sections['names']),
        )

    def checked_against(self, program: Program, ontology: Ontology) -> Self:
        errors: list[str] = []
        if self.oeo_version != ontology.version:
            errors.append(f'sidecar: oeo_version {self.oeo_version} does not match the loaded OEO {ontology.version}.')
        if self.mathspec_version != mathspec.__version__:
            errors.append(
                f'sidecar: mathspec_version {self.mathspec_version} does not match the installed '
                f'mathspec {mathspec.__version__}.'
            )
        kinds = declared(program)
        dimensions = {name for name, kind in kinds.items() if kind == 'dimension'}
        for section, entries, known in (
            ('dimensions', self.dimensions, dimensions),
            ('names', self.names, kinds.keys() - dimensions),
        ):
            for name, entry in entries.items():
                where = f'sidecar: {section}.{name}:'
                if name not in known:
                    errors.append(f'{where} is not declared by the spec. {did_you_mean(name, known)}')
                    continue
                if entry.unit is not None and kinds[name] not in VALUED_KINDS:
                    errors.append(f"{where} 'unit:' is allowed on parameters, variables and expressions only.")
                if entry.about is not None and not ontology.exists(entry.about):
                    errors.append(f'{where} about {compact(entry.about)} is not in OEO {ontology.version}.')
                elif entry.about is not None and ontology.is_deprecated(entry.about):
                    errors.append(
                        f"{where} about {compact(entry.about)} ('{ontology.label(entry.about)}') is deprecated "
                        f'in OEO {ontology.version}.'
                    )
        if errors:
            raise SidecarError('\n'.join(sorted(errors)))
        return self

    def entry_of(self, name: str, kind: str) -> Entry | None:
        return (self.dimensions if kind == 'dimension' else self.names).get(name)

    @property
    def units(self) -> Mapping[str, str]:
        return {name: entry.unit for name, entry in self.names.items() if entry.unit is not None}


def _version(raw: Mapping[str, object], key: str, errors: list[str]) -> str:
    if key not in raw:
        errors.append(f"sidecar: '{key}:' is missing.")
        return ''
    value = raw[key]
    if not isinstance(value, str):
        errors.append(f'sidecar: {key}: must be a string, got {type(value).__name__} {value!r}. Quote it.')
        return ''
    return value


def _section(raw: Mapping[str, object], key: str, errors: list[str]) -> dict[str, Entry]:
    section = raw.get(key)
    if section is None:
        return {}
    if not isinstance(section, Mapping):
        errors.append(f'sidecar: {key}: must be a mapping of names to entries, got {type(section).__name__}.')
        return {}
    return {str(name): _entry(f'sidecar: {key}.{name}:', spec, errors) for name, spec in section.items()}


def _entry(where: str, spec: object, errors: list[str]) -> Entry:
    if not isinstance(spec, Mapping):
        errors.append(f'{where} must be a mapping with keys {", ".join(_ENTRY_KEYS)}, got {type(spec).__name__}.')
        return Entry()
    found = len(errors)
    unknown = set(spec) - set(_ENTRY_KEYS)
    if unknown:
        errors.append(f'{where} unknown key(s) {sorted(unknown)}. Valid keys: {", ".join(_ENTRY_KEYS)}.')
    wrong = [key for key in _ENTRY_KEYS if key in spec and not isinstance(spec[key], str)]
    errors.extend(f'{where} {key}: must be a string, got {type(spec[key]).__name__}. Quote it.' for key in wrong)
    if len(errors) > found:
        return Entry()
    about, match, unit, note = (cast(str | None, spec.get(key)) for key in _ENTRY_KEYS)
    if match is not None and match not in _MATCHES:
        errors.append(f'{where} unknown match {match!r}. Valid matches: {", ".join(_MATCHES)}.')
    elif about is not None and match is None:
        errors.append(f"{where} 'about:' needs 'match:' set to exact, close or broad.")
    elif about is not None and match == 'none':
        errors.append(f"{where} 'match: none' forbids 'about:'. Drop one of them.")
    elif about is None and match not in (None, 'none'):
        errors.append(f"{where} 'match: {match}' needs 'about:'. Write the OEO class, or match: none.")
    if about is not None:
        about = _expanded(where, about, errors)
    if unit is not None:
        _parsed(where, unit, errors)
    return Entry(about=about, match=cast(Match | None, match), unit=unit, note=note)


def _expanded(where: str, curie: str, errors: list[str]) -> str | None:
    try:
        return expand(curie)
    except OntologyError as error:
        errors.append(f'{where} about: {error}')
        return None


def _parsed(where: str, unit: str, errors: list[str]) -> None:
    try:
        parse_unit(unit)
    except (pint.PintError, ValueError, TokenError) as error:
        errors.append(f'{where} unit {unit!r} does not parse: {error}')
