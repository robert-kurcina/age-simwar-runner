"""Compatibility alias; implementation is in narrative.runtime.emotions."""
import sys
from narrative.runtime import emotions as _implementation

sys.modules[__name__] = _implementation
