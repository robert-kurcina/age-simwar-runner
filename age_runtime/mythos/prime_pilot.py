"""Compatibility alias; implementation is in narrative.runtime.prime_pilot."""
import sys
from narrative.runtime import prime_pilot as _implementation

sys.modules[__name__] = _implementation
