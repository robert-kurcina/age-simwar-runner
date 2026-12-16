"""Compatibility alias; implementation is in narrative.runtime.character_primes."""
import sys
from narrative.runtime import character_primes as _implementation

sys.modules[__name__] = _implementation
