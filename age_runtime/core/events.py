"""Compatibility alias; implementation is in strategic.runtime.events."""
import sys
from strategic.runtime import events as _implementation

sys.modules[__name__] = _implementation
