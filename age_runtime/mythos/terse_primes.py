"""Compatibility alias; implementation is in narrative.runtime.terse_primes."""
import sys
from narrative.runtime import terse_primes as _implementation

sys.modules[__name__] = _implementation
