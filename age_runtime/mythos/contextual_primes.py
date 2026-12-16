"""Compatibility alias; implementation is in narrative.runtime.contextual_primes."""
import sys
from narrative.runtime import contextual_primes as _implementation

sys.modules[__name__] = _implementation
