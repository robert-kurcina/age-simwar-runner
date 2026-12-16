"""Compatibility alias; implementation is in narrative.runtime.medical."""
import sys
from narrative.runtime import medical as _implementation

sys.modules[__name__] = _implementation
