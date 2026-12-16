"""Compatibility alias; implementation is in strategic.runtime.staff_briefing."""
import sys
from strategic.runtime import staff_briefing as _implementation

sys.modules[__name__] = _implementation
