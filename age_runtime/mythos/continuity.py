"""Compatibility alias; implementation is in narrative.runtime.continuity."""
import sys
from narrative.runtime import continuity as _implementation

sys.modules[__name__] = _implementation
