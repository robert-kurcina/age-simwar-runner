"""Compatibility alias; implementation is in strategic.runtime.draft_rehearsal."""
import sys
from strategic.runtime import draft_rehearsal as _implementation

sys.modules[__name__] = _implementation
