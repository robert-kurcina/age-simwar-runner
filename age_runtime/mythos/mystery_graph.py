"""Compatibility alias; implementation is in narrative.runtime.mystery_graph."""
import sys
from narrative.runtime import mystery_graph as _implementation

sys.modules[__name__] = _implementation
