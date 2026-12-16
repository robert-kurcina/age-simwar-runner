"""Compatibility alias; implementation is in strategic.runtime.local_model."""
import sys
from strategic.runtime import local_model as _implementation

sys.modules[__name__] = _implementation
