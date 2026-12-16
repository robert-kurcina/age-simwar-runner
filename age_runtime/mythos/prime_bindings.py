"""Compatibility alias; implementation is in narrative.runtime.prime_bindings."""
import sys
from narrative.runtime import prime_bindings as _implementation

sys.modules[__name__] = _implementation
