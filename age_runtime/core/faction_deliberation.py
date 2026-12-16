"""Compatibility alias; implementation is in strategic.runtime.faction_deliberation."""
import sys
from strategic.runtime import faction_deliberation as _implementation

sys.modules[__name__] = _implementation
