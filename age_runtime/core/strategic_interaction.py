"""Compatibility alias; implementation is in strategic.runtime.strategic_interaction."""
import sys
from strategic.runtime import strategic_interaction as _implementation

sys.modules[__name__] = _implementation
