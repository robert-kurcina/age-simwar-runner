"""Compatibility alias; implementation is in narrative.runtime.native_adjudication."""
import sys
from narrative.runtime import native_adjudication as _implementation

sys.modules[__name__] = _implementation
