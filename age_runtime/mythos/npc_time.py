"""Compatibility alias; implementation is in narrative.runtime.npc_time."""
import sys
from narrative.runtime import npc_time as _implementation

sys.modules[__name__] = _implementation
