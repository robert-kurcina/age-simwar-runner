"""Compatibility alias; implementation is in narrative.runtime.pc_leverage."""
import sys
from narrative.runtime import pc_leverage as _implementation

sys.modules[__name__] = _implementation
