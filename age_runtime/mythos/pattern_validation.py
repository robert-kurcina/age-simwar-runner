"""Compatibility alias; implementation is in narrative.runtime.pattern_validation."""
import sys
from narrative.runtime import pattern_validation as _implementation

sys.modules[__name__] = _implementation
