"""Compatibility alias; implementation is in narrative.runtime.expressive_primes."""
import sys
from narrative.runtime import expressive_primes as _implementation

sys.modules[__name__] = _implementation
