"""Compatibility alias; implementation is in narrative.runtime.npc_morale."""
import sys
from narrative.runtime import npc_morale as _implementation

sys.modules[__name__] = _implementation
