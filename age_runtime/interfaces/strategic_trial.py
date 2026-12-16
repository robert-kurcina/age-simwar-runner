"""Compatibility alias; implementation is in strategic.runtime.strategic_trial."""
import sys
from strategic.runtime import strategic_trial as _implementation

sys.modules[__name__] = _implementation
