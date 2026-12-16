"""Compatibility alias; implementation is in narrative.runtime.vocal_delivery."""
import sys
from narrative.runtime import vocal_delivery as _implementation

sys.modules[__name__] = _implementation
