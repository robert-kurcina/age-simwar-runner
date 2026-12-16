"""Compatibility alias; implementation is in strategic.runtime.terminal_debrief."""
import sys
from strategic.runtime import terminal_debrief as _implementation

sys.modules[__name__] = _implementation
