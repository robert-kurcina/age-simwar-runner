"""Compatibility alias; implementation is in narrative.runtime.pattern_compiler."""
import sys
from narrative.runtime import pattern_compiler as _implementation

sys.modules[__name__] = _implementation
