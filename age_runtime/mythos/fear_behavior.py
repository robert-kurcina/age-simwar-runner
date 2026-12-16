"""Compatibility alias; implementation is in narrative.runtime.fear_behavior."""
import sys
from narrative.runtime import fear_behavior as _implementation

sys.modules[__name__] = _implementation
