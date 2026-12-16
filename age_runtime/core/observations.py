"""Compatibility alias; implementation is in strategic.runtime.observations."""
import sys
from strategic.runtime import observations as _implementation

sys.modules[__name__] = _implementation
