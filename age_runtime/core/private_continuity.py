"""Compatibility alias; implementation is in strategic.runtime.private_continuity."""
import sys
from strategic.runtime import private_continuity as _implementation

sys.modules[__name__] = _implementation
