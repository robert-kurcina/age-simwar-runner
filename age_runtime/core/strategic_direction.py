"""Compatibility alias; implementation is in strategic.runtime.strategic_direction."""
import sys
from strategic.runtime import strategic_direction as _implementation

sys.modules[__name__] = _implementation
