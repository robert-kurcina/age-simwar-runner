"""Compatibility alias; implementation is in narrative.runtime.prime_library."""
import sys
from narrative.runtime import prime_library as _implementation

sys.modules[__name__] = _implementation
