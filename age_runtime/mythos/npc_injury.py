"""Compatibility alias; implementation is in narrative.runtime.npc_injury."""
import sys
from narrative.runtime import npc_injury as _implementation

sys.modules[__name__] = _implementation
