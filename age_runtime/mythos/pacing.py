"""Compatibility alias; implementation is in narrative.runtime.pacing."""
import sys
from narrative.runtime import pacing as _implementation

sys.modules[__name__] = _implementation
