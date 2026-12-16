"""Compatibility alias; implementation is in narrative.runtime.genre."""
import sys
from narrative.runtime import genre as _implementation

sys.modules[__name__] = _implementation
