import pytest

from app.services.python_sandbox import validate_python


def test_validate_python_allows_pandas_import() -> None:
    validate_python("import pandas as pd\nprint('ok')")


def test_validate_python_blocks_os_import() -> None:
    with pytest.raises(ValueError):
        validate_python("import os\nprint(os.getcwd())")


def test_validate_python_blocks_eval() -> None:
    with pytest.raises(ValueError):
        validate_python("eval('1 + 1')")

