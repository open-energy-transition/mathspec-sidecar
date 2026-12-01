import mathspec
import pytest

from tests.conftest import SPECS


@pytest.mark.parametrize('name', ['library_generator', 'times_capacity', 'osemosys'])
def test_vendored_spec_loads(name: str) -> None:
    assert mathspec.to_spec(SPECS / f'{name}.yaml').program.parameters
