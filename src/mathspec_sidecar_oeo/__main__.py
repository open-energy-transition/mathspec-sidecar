import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import mathspec
from mathspec.program import Program

from mathspec_sidecar_oeo.ontology import Ontology
from mathspec_sidecar_oeo.report import comparison_table, coverage_table, unit_report_markdown
from mathspec_sidecar_oeo.sidecar import Sidecar
from mathspec_sidecar_oeo.units import check_units

__all__ = ['main']


def _loaded(spec: Path, sidecar_path: Path, ontology: Ontology | None = None) -> tuple[Program, Sidecar, Ontology]:
    program = mathspec.to_spec(spec).program
    sidecar = Sidecar.load(sidecar_path)
    ontology = ontology or Ontology.load(sidecar.oeo_version)
    return program, sidecar.checked_against(program, ontology), ontology


def _pair(text: str) -> tuple[Path, Path]:
    spec, separator, sidecar = text.partition('=')
    if not separator or not spec or not sidecar:
        raise argparse.ArgumentTypeError(f'{text!r} is not SPEC=SIDECAR.')
    return Path(spec), Path(sidecar)


def _check(args: argparse.Namespace) -> int:
    program, sidecar, _ = _loaded(args.spec, args.sidecar)
    report = check_units(program, sidecar.units)
    print(unit_report_markdown(report))
    return 1 if report.issues else 0


def _coverage(args: argparse.Namespace) -> int:
    print(coverage_table(*_loaded(args.spec, args.sidecar)))
    return 0


def _compare(args: argparse.Namespace) -> int:
    (first, *rest) = args.pairs
    program, sidecar, ontology = _loaded(*first)
    columns = [(first[0].stem, program, sidecar)]
    for spec, sidecar_path in rest:
        program, sidecar, _ = _loaded(spec, sidecar_path, ontology)
        columns.append((spec.stem, program, sidecar))
    print(comparison_table(columns, ontology))
    return 0


_COMMANDS: dict[str, Callable[[argparse.Namespace], int]] = {
    'check': _check,
    'coverage': _coverage,
    'compare': _compare,
}


def _parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog='mathspec-oeo', description='OEO sidecars for mathspec specs.')
    commands = root.add_subparsers(dest='command', required=True)
    for name, text in (
        ('check', 'check a sidecar and the units of a spec; exit 1 on any unit issue'),
        ('coverage', 'print the OEO coverage of a spec as Markdown'),
    ):
        command = commands.add_parser(name, help=text)
        command.add_argument('spec', type=Path)
        command.add_argument('sidecar', type=Path)
    command = commands.add_parser('compare', help='print names of several specs grouped by OEO class as Markdown')
    command.add_argument('pairs', nargs='+', type=_pair, metavar='SPEC=SIDECAR')
    return root


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    return _COMMANDS[args.command](args)


if __name__ == '__main__':
    sys.exit(main())
