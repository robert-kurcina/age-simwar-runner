"""Compatibility alias; implementation is in strategic.runtime.strategic_settlement."""
import sys
from strategic.runtime import strategic_settlement as _implementation

sys.modules[__name__] = _implementation
