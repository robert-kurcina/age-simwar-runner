"""Compatibility alias; implementation is in narrative.runtime.fear_cascades."""
import sys
from narrative.runtime import fear_cascades as _implementation

sys.modules[__name__] = _implementation
