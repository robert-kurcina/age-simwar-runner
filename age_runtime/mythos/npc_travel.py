"""Compatibility alias; implementation is in narrative.runtime.npc_travel."""
import sys
from narrative.runtime import npc_travel as _implementation

sys.modules[__name__] = _implementation
