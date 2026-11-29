# -*- coding: utf-8 -*-
import os
import tempfile

import pytest

# Must happen before bowtally.config is imported anywhere.
os.environ["BOWTALLY_DATA_DIR"] = tempfile.mkdtemp(prefix="bowtally_test_")

try:
    from PySide6 import QtCore
except ImportError:                      # tests that need Qt skip themselves
    QtCore = None

if QtCore is not None:
    _INI = os.path.join(tempfile.mkdtemp(prefix="bowtally_test_settings_"), "settings.ini")
    _RealSettings = QtCore.QSettings

    class _IsolatedSettings(_RealSettings):
        """QSettings(org, app) always uses the Windows registry (setDefaultFormat is ignored), so
        every dialog size, filter and column choice a test saved landed in the developer's real
        settings. The two-argument form is redirected to a private ini file; static helpers
        (setDefaultFormat, setPath) and the other constructors behave as before."""

        def __init__(self, *args):
            if len(args) == 2 and all(isinstance(a, str) for a in args):
                super().__init__(_INI, _RealSettings.Format.IniFormat)
            else:
                super().__init__(*args)

    # before bowtally is imported, so that `from PySide6.QtCore import QSettings` gets it
    QtCore.QSettings = _IsolatedSettings


@pytest.fixture(autouse=True)
def _fresh_settings():
    """Every test starts without saved sizes, filters or column choices."""
    if QtCore is not None and os.path.exists(_INI):
        os.remove(_INI)
    yield
