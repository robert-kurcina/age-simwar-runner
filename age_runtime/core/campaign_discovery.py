"""Compatibility alias; implementation is in strategic.runtime.campaign_discovery."""
import sys
from strategic.runtime import campaign_discovery as _implementation

sys.modules[__name__] = _implementation
