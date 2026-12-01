from collections.abc import Iterable, Sequence

from mathspec.program import Program

from mathspec_sidecar_oeo.ontology import Ontology, compact
from mathspec_sidecar_oeo.sidecar import VALUED_KINDS, Entry, Sidecar, declared
from mathspec_sidecar_oeo.units import UnitReport

__all__ = ['comparison_table', 'coverage_table', 'unit_report_markdown']

_NOT_REVIEWED = 'not reviewed'


def _cell(text: str | None) -> str:
    return '' if text is None else ' '.join(text.split()).replace('|', '\\|')


def _table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    lines = [header, ['---'] * len(header), *rows]
    return '\n'.join(f'| {" | ".join(line)} |' for line in lines)


def coverage_table(program: Program, sidecar: Sidecar, ontology: Ontology) -> str:
    rows = []
    counts = dict.fromkeys(('exact or close', 'broad', 'none', _NOT_REVIEWED), 0)
    for name, kind in declared(program).items():
        entry = sidecar.entry_of(name, kind)
        if entry is None and kind != 'dimension' and kind not in VALUED_KINDS:
            continue
        entry = entry or Entry()
        match = entry.match or _NOT_REVIEWED
        if kind in ('parameter', 'variable'):
            counts['exact or close' if match in ('exact', 'close') else match] += 1
        about = (f'`{compact(entry.about)}`', ontology.label(entry.about)) if entry.about else ('', '')
        rows.append((f'`{name}`', kind, *about, match, _cell(entry.unit), _cell(entry.note)))
    total = sum(counts.values())
    shares = ', '.join(f'{label} {count} of {total}' for label, count in counts.items())
    return '\n\n'.join(
        (
            f'OEO {ontology.version}, mathspec {sidecar.mathspec_version}.',
            _table(('Name', 'Kind', 'OEO CURIE', 'OEO label', 'Match', 'Unit', 'Note'), rows),
            f'Non-given parameters and variables: {shares}.',
        )
    )


def comparison_table(columns: Sequence[tuple[str, Program, Sidecar]], ontology: Ontology) -> str:
    cells: dict[str, list[list[str]]] = {}
    for column, (_, program, sidecar) in enumerate(columns):
        for name, kind in declared(program).items():
            entry = sidecar.entry_of(name, kind)
            if entry is None or entry.about is None:
                continue
            row = cells.setdefault(entry.about, [[] for _ in columns])
            details = ', '.join(text for text in (kind, entry.unit, entry.match) if text)
            row[column].append(f'`{name}` ({details})')
    order = sorted(cells, key=lambda iri: (ontology.label(iri), iri))
    rows = [(ontology.label(iri), f'`{compact(iri)}`', *('<br>'.join(names) for names in cells[iri])) for iri in order]
    return _table(('OEO label', 'OEO CURIE', *(title for title, _, _ in columns)), rows)


def unit_report_markdown(report: UnitReport) -> str:
    objective = f'`{report.objective}`' if report.objective else 'none or unknown'
    issues = _table(('Where', 'Message'), ((issue.where, _cell(issue.message)) for issue in report.issues))
    return '\n\n'.join(
        (
            f'**Objective unit:** {objective}',
            f'**Issues ({len(report.issues)})**',
            issues if report.issues else 'None.',
            *_listing('Checked', report.checked),
            *_listing('Unchecked', report.unchecked),
        )
    )


def _listing(title: str, items: Sequence[str]) -> tuple[str, str]:
    return f'**{title} ({len(items)})**', '\n'.join(f'- `{item}`' for item in items) or 'None.'
