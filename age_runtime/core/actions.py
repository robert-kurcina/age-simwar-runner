"""Compatibility alias; implementation is in strategic.runtime.actions."""
import sys
from strategic.runtime import actions as _implementation

sys.modules[__name__] = _implementation
