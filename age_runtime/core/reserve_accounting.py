"""Compatibility alias; implementation is in strategic.runtime.reserve_accounting."""
import sys
from strategic.runtime import reserve_accounting as _implementation

sys.modules[__name__] = _implementation
