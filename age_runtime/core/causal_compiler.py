"""Compatibility alias; implementation is in strategic.runtime.causal_compiler."""
import sys
from strategic.runtime import causal_compiler as _implementation

sys.modules[__name__] = _implementation
