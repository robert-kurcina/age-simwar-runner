"""Compatibility alias; implementation is in narrative.runtime.dramatic_pools."""
import sys
from narrative.runtime import dramatic_pools as _implementation

sys.modules[__name__] = _implementation
