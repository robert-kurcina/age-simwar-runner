"""Compatibility alias; implementation is in strategic.runtime.transition_preview."""
import sys
from strategic.runtime import transition_preview as _implementation

sys.modules[__name__] = _implementation
