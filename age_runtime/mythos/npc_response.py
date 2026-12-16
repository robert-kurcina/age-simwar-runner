"""Compatibility alias; implementation is in narrative.runtime.npc_response."""
import sys
from narrative.runtime import npc_response as _implementation

sys.modules[__name__] = _implementation
