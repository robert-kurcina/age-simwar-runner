"""Compatibility alias; implementation is in narrative.runtime.expectations."""
import sys
from narrative.runtime import expectations as _implementation

sys.modules[__name__] = _implementation
