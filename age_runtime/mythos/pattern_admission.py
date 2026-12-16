"""Compatibility alias; implementation is in narrative.runtime.pattern_admission."""
import sys
from narrative.runtime import pattern_admission as _implementation

sys.modules[__name__] = _implementation
