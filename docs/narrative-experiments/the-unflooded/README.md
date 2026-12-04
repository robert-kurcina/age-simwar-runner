# The Unflooded — AGE Narrative v15 Epic experiment archive

Completed 2026-12-04. Read the [experimental evidence and limitations](the-unflooded-experiment-evidence.md) first. This is Arm C (AGE + DXD/Fear!) exploratory evidence, not an independent or blinded experiment. Do not feed this index, private checkpoints, GM packets, or the full retrospective transcript to a player or to a fresh replacement GM beyond the selected checkpoint. The repository archive contains GM-private material.

## Primary result

100 completed advisory Spotlights; 107 marked player contributions; 187 native Turns; 720 committed operations, verified by exact replay on engine `4095ab6574e9b725ec3b4573bb3485cdae3d39cb`, source `7f8b7a9c14311f1f1adfe38348c8f7af9cb7e072b7b3005e892ef37b5ed2c3e4`; terminal revision `fc30f3f3397c4062f660aef949992505b38daf825ab428c1c71e3556dbd1eb39`. Fictional time 1937-08-23 18:00 to 1937-09-09 09:47:52; voluntary authored terminal departure, not a hard budget stop. HP 16/16, BP 9/12, Injury 3, peak/final Stress 50/16, Fear 0, XP 70, 15 recorded Tests (5 pass / 10 fail). All eight Major NPCs finish at zero Weariness, 39 journeys; no daily NPC schedules. Do not mistake the same-context authored choice of departure for independent human UAT.

| Checkpoint | Committed operations | Established GM Facts | Full GM JSON bytes | Compact GM JSON bytes |
|---:|---:|---:|---:|---:|
| 34 | 262 | 81 | 85157 | 62856 |
| 50 | 374 | 114 | 104248 | 68308 |
| 62 | 450 | 138 | 120591 | 70398 |
| 76 | 544 | 166 | 139289 | 74475 |
| 90 | 645 | 192 | 157941 | 72957 |
| 100, immediately pre-departure | 719 | 208 | 168681 | 71206 |

The full terminal trajectory contains 720 operations including departure; the comparable S100 projection is from operation 719. Compact JSON grew 13.3% from S34 to S100. This measures serialized projection size, not token consumption, model throughput or constant-memory scaling. State Anchoring is supported for deterministic persistence and inspected epistemic scopes, not guaranteed semantic truth; recall of dormant facts was deliberately assisted. Dramatic direction remained inconsistent, especially psychological horror, conservative GM choices and mundane negotiations. No claim of superiority to Vanilla or independent NPC agency.

## Artifacts

| File | Purpose |
|---|---|
| [Player transcript](the-unflooded-player-transcript-100.md) | All 100 Spotlights; player-facing |
| [Terminal evidence](the-unflooded-selective-terminal-100.zip) | Exact opening, session, preterminal state, operation receipts, projections, actor packets, metrics and reproduction scripts |
| [Selective S18](the-unflooded-selective-spotlight18.zip) | Corrected prefix, pre-overnight boundary and diagnostic evidence |
| [Selective S34](the-unflooded-selective-spotlight34.zip) | Corrected trajectory |
| [Selective S50](the-unflooded-selective-spotlight50.zip) | Midpoint; candidate replacement-GM experiment |
| [Selective S62](the-unflooded-selective-spotlight62.zip) | Later checkpoint |
| [Selective S76](the-unflooded-selective-spotlight76.zip) | Later checkpoint |
| [Selective S90](the-unflooded-selective-spotlight90.zip) | Pre-final segment |
| [Legacy S31](the-unflooded-legacy-spotlight31.zip) | Original uncorrected run; not the current trajectory |
| [Exact merged runtime bundle](age-runtime-4095ab65-artifact-15825517476.zip) | GitHub Actions artifact 15825517476; Tests and runtime bundle passed for #672 merged main |

All eleven original files are retained byte-for-byte; verify `sha256sum -c SHA256SUMS` in this directory (macOS: `shasum -a 256 -c SHA256SUMS`). ZIPs with internal SHA256SUMS were checked before archival. For reproduction extract the runtime bundle and its nested runner-source.zip, and the selected checkpoint package to separate directories. Follow the package README and run replay.py with PYTHONPATH pointing to the extracted age-simwar-runner source. Some historical diagnostic scripts reference original absolute paths; the portable replay command is the primary verification route. Never rerun play scripts against a terminal session. The exact older #669 runtime is identifiable from the legacy package; this archived runtime is the corrected #672 merged engine.

## Research continuation

Arm C is closed, not a new gameplay continuation target. Proposed next: use a fresh GM context from a preterminal retained checkpoint (S50 is a useful midpoint), permitted source material and existing compact projection/retrieval only; do not expose later events. Test actual recall, identity, knowledge boundaries, genre and commitment continuity. Then compare extended Vanilla (A), Vanilla + DXD/Fear! (B), and AGE (C) with comparable opening, source access and model conditions. Keep independent selected NPC inference (D) as an optional subsequent comparison. Report real token usage only when instrumented, and distinguish authored choices from independent model responses. No new scheduling, validation agent, longitudinal harness, forced quota or runtime expansion authorized by this archive. The known issues (stale August 28 notice, unsupported Alva fall elaboration, dialogue elapsed-time plausibility, conditional recovery guard, conservative GM direction) remain evidence-gated.
