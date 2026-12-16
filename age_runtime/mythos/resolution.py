"""Compatibility alias; implementation is in narrative.runtime.resolution."""
import sys
from narrative.runtime import resolution as _implementation

sys.modules[__name__] = _implementation
