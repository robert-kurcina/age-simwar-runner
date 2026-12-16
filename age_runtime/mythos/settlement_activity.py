"""Compatibility alias; implementation is in narrative.runtime.settlement_activity."""
import sys
from narrative.runtime import settlement_activity as _implementation

sys.modules[__name__] = _implementation
