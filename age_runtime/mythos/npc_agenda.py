"""Compatibility alias; implementation is in narrative.runtime.npc_agenda."""
import sys
from narrative.runtime import npc_agenda as _implementation

sys.modules[__name__] = _implementation
