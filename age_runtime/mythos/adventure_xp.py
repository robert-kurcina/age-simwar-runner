"""Compatibility alias; implementation is in narrative.runtime.adventure_xp."""
import sys
from narrative.runtime import adventure_xp as _implementation

sys.modules[__name__] = _implementation
