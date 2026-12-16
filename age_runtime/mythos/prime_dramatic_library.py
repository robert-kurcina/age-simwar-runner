"""Compatibility alias; implementation is in narrative.runtime.prime_dramatic_library."""
import sys
from narrative.runtime import prime_dramatic_library as _implementation

sys.modules[__name__] = _implementation
