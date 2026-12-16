"""Compatibility alias; implementation is in narrative.runtime.prime_decks."""
import sys
from narrative.runtime import prime_decks as _implementation

sys.modules[__name__] = _implementation
