"""Compatibility alias; implementation is in narrative.runtime.player_recap."""
import sys
from narrative.runtime import player_recap as _implementation

sys.modules[__name__] = _implementation
