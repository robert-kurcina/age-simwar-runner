"""Compatibility alias; implementation is in narrative.runtime.prime_host."""
import sys
from narrative.runtime import prime_host as _implementation

sys.modules[__name__] = _implementation
