"""Compatibility alias; implementation is in strategic.runtime.actors."""
import sys
from strategic.runtime import actors as _implementation

sys.modules[__name__] = _implementation
