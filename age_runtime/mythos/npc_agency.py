"""Compatibility alias; implementation is in narrative.runtime.npc_agency."""
import sys
from narrative.runtime import npc_agency as _implementation

sys.modules[__name__] = _implementation
