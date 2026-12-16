"""Compatibility alias; implementation is in narrative.runtime.aftermath."""
import sys
from narrative.runtime import aftermath as _implementation

sys.modules[__name__] = _implementation
