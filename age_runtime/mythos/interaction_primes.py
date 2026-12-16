"""Compatibility alias; implementation is in narrative.runtime.interaction_primes."""
import sys
from narrative.runtime import interaction_primes as _implementation

sys.modules[__name__] = _implementation
