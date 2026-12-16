"""Compatibility alias; implementation is in narrative.runtime.creative_exchange."""
import sys
from narrative.runtime import creative_exchange as _implementation

sys.modules[__name__] = _implementation
