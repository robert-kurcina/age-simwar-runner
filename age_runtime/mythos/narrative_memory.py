"""Compatibility alias; implementation is in narrative.runtime.narrative_memory."""
import sys
from narrative.runtime import narrative_memory as _implementation

sys.modules[__name__] = _implementation
