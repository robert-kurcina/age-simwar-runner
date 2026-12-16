"""Compatibility alias; implementation is in strategic.runtime.interactive_play."""
import sys
from strategic.runtime import interactive_play as _implementation

sys.modules[__name__] = _implementation
