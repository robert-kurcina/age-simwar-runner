"""Compatibility alias; implementation is in strategic.runtime.referee_exchange."""
import sys
from strategic.runtime import referee_exchange as _implementation

sys.modules[__name__] = _implementation
