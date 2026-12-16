"""Compatibility alias; implementation is in strategic.runtime.narrative."""
import sys
from strategic.runtime import narrative as _implementation

sys.modules[__name__] = _implementation
