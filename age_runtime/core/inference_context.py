"""Compatibility alias; implementation is in strategic.runtime.inference_context."""
import sys
from strategic.runtime import inference_context as _implementation

sys.modules[__name__] = _implementation
