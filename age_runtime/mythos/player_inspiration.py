"""Compatibility alias; implementation is in narrative.runtime.player_inspiration."""
import sys
from narrative.runtime import player_inspiration as _implementation

sys.modules[__name__] = _implementation
