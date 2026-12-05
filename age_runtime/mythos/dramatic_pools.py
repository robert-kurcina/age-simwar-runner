"""Private, reviewed cross-scenario manifests. Broad compatibility, not scene eligibility."""
import hashlib

SOURCE_PINS = {
    'narrative-v15-fear-contextual-events.md': 'b99f7d245a1f7105e0c53b0de239e0893ef8b3b9',
    'narrative-v15-fear-trust-boothbay-events.md': 'ed2d56b77da9da47ba9cddfbca3c6cc0589ec023',
}
VERSION = 'fear-reuse-v1'
MANIFESTS = {
    'ram-island': {
        'universal': 'U07 U45 U41 U42 U58 U74 W29 W70 W80 T21 T39 T47 B44',
        'genre': 'U03 U09 U39 B17',
        'campaign': 'U04 U57 U60 B03 B16 B23 B26 B28 B35 B38 B24 B25',
        'scenario': 'U68 W44 W64',
    },
    'castine': {
        'universal': 'U07 U11 U25 U27 U29 U45 U65 U66 U74 W30 W53 W62 W70 W78 W80 T12 T13 T14 T17 T19 T20 T21 T39 T47 B40',
        'genre': 'U09 U58',
        'campaign': 'T29 T30 W24 W27',
        'scenario': 'T15 T37 T38 B39',
    },
    'last-dry-road': {
        'universal': 'U10 U12 U24 U29 U41 U42 U43 U58 U62 U70 U75 U76 W28 W29 W44 W54 W65 W74 W76 W78',
        'genre': 'U09 U39 U49 B02 B14 B16 B17',
        'campaign': 'U04 U17 U51 U57 U60 W52 W55 B26 B28 B29 B31 B35 B38 B24 B25 B30',
        'scenario': 'W26 B44',
    },
}
PROFILES = {
    'ram-island-revised-s24-dxd-responsive': 'ram-island',
    'ram-island-revised-dxd-private-pacing': 'ram-island',
    'ram-island-fertile-dxd-private-pacing': 'ram-island',
    'castine-revised-s24-dxd-responsive': 'castine',
    'last-dry-road-s24-dxd-responsive': 'last-dry-road',
    'last-dry-road-relief-s24-dxd-responsive': 'last-dry-road',
    'last-dry-road-s24-dxd-fear': 'last-dry-road',
    'last-dry-road-relief-s24-dxd-fear': 'last-dry-road',
}

# The earlier Adventures have authored key NPCs but no Crucible drives.
# These are the existing native IDs, not new actors or changed motivations.
MAJOR_ROSTERS = {
    'ram-island': ('matteo', 'keeper', 'clerk'),
    'castine': ('martha', 'zebediah', 'ree', 'imogen', 'sheriff', 'minister'),
    'last-dry-road': ('foreperson', 'assistant', 'resident', 'daughter'),
}


def major_ids(scenario):
    roster = set(MAJOR_ROSTERS.get(PROFILES.get(scenario), ()))
    if scenario == 'ram-island-fertile-dxd-private-pacing':
        roster.add('counterpart')
    return roster


def manifest_for(scenario):
    family = PROFILES.get(scenario)
    if family is None:
        raise ValueError('unsupported shared dramatic pool')
    return {'version': VERSION, 'scenario': scenario,
            'layers': {layer: ids.split() for layer, ids in MANIFESTS[family].items()}}


def load_sources(directory):
    """Fail closed if a reviewed source changes; review/reversion explicitly."""
    sources = {}
    for name, expected in sorted(SOURCE_PINS.items()):
        raw = (directory / name).read_bytes()
        actual = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
        if actual != expected:
            raise ValueError('shared dramatic source changed; review required')
        sources[name] = raw.decode('utf-8')
    return sources
