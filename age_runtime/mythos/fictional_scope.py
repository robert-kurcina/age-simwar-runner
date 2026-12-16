"""Compatibility alias; implementation is in narrative.runtime.fictional_scope."""
import sys
from narrative.runtime import fictional_scope as _implementation

sys.modules[__name__] = _implementation
