"""Compatibility alias; implementation is in strategic.runtime.economy."""
import sys
from strategic.runtime import economy as _implementation

sys.modules[__name__] = _implementation
