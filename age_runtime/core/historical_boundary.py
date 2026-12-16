"""Compatibility alias; implementation is in strategic.runtime.historical_boundary."""
import sys
from strategic.runtime import historical_boundary as _implementation

sys.modules[__name__] = _implementation
