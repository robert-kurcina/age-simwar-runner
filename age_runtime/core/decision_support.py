"""Compatibility alias; implementation is in strategic.runtime.decision_support."""
import sys
from strategic.runtime import decision_support as _implementation

sys.modules[__name__] = _implementation
