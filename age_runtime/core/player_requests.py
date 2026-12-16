"""Compatibility alias; implementation is in strategic.runtime.player_requests."""
import sys
from strategic.runtime import player_requests as _implementation

sys.modules[__name__] = _implementation
