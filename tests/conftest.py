from pathlib import Path

import pytest

from mathspec_sidecar_oeo.ontology import Ontology

FIXTURES = Path(__file__).parent / 'fixtures'
SPECS = FIXTURES / 'specs'
MINI = FIXTURES / 'oeo-mini.owl'


@pytest.fixture(scope='session')
def ontology() -> Ontology:
    return Ontology.from_file(MINI)
