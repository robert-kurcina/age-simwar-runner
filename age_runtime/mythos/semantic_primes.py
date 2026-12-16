"""Compatibility alias; implementation is in narrative.runtime.semantic_primes."""
import sys
from narrative.runtime import semantic_primes as _implementation

sys.modules[__name__] = _implementation
