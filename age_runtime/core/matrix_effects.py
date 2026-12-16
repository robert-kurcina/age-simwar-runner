"""Compatibility alias; implementation is in strategic.runtime.matrix_effects."""
import sys
from strategic.runtime import matrix_effects as _implementation

sys.modules[__name__] = _implementation
