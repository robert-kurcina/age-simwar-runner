"""Compatibility alias; implementation is in narrative.runtime.beats."""
import sys
from narrative.runtime import beats as _implementation

sys.modules[__name__] = _implementation
