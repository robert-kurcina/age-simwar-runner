"""Compatibility alias; implementation is in strategic.runtime.event_generator."""
import sys
from strategic.runtime import event_generator as _implementation

sys.modules[__name__] = _implementation
