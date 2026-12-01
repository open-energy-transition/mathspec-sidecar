from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / 'fixtures'
SPECS = FIXTURES / 'specs'


@pytest.fixture
def spec_path() -> Path:
    return SPECS
