"""Compatibility alias; implementation is in strategic.runtime.negotiation."""
import sys
from strategic.runtime import negotiation as _implementation

sys.modules[__name__] = _implementation
