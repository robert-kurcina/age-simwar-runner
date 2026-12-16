"""Compatibility alias; implementation is in strategic.runtime.stock_accounting."""
import sys
from strategic.runtime import stock_accounting as _implementation

sys.modules[__name__] = _implementation
