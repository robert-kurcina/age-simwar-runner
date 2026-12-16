"""Compatibility alias; implementation is in strategic.runtime.concern_exchange."""
import sys
from strategic.runtime import concern_exchange as _implementation

sys.modules[__name__] = _implementation
