"""Compatibility alias; implementation is in strategic.runtime.diplomacy."""
import sys
from strategic.runtime import diplomacy as _implementation

sys.modules[__name__] = _implementation
