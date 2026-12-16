"""Compatibility alias; implementation is in strategic.runtime.strategic_cycle."""
import sys
from strategic.runtime import strategic_cycle as _implementation

sys.modules[__name__] = _implementation
