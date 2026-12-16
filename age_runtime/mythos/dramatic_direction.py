"""Compatibility alias; implementation is in narrative.runtime.dramatic_direction."""
import sys
from narrative.runtime import dramatic_direction as _implementation

sys.modules[__name__] = _implementation
