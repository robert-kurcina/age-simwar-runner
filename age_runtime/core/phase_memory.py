"""Compatibility alias; implementation is in strategic.runtime.phase_memory."""
import sys
from strategic.runtime import phase_memory as _implementation

sys.modules[__name__] = _implementation
