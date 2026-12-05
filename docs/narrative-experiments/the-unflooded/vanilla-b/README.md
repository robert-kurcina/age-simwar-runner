# The Unflooded — Vanilla GM + manual DXD (Arm B)

Completed 2026-12-04; 100 Spotlights, 100 authored player contributions, 22 manual Tests (11 pass/11 fail), zero AGE operations. Same-context exploratory GM/player/NPC authorship with prior C knowledge, not independent inference or a controlled causal comparison. No AGE runtime state enforcement; selective DXD, approximate time, no Favor/Drama/Inspiration. See [terminal documentation](s100/README.md), [complete transcript](s100/transcript.md), [dice receipts](s100/dice.jsonl) and [prospective Test log](s100/prospective-tests.jsonl) (covers S51 onward only).

| S | Transcript words | UTF-8 bytes | Tests | Current/peak Stress |
|---:|---:|---:|---:|---:|
| [18](s18/README.md) | 3749 | 21443 | 2 | 22/22 |
| [34](s34/README.md) | 7139 | 40523 | 6 | 6/22 |
| [50](s50/README.md) | 10892 | 61906 | 10 | 8/22 |
| [62](s62/README.md) | 13944 | 79170 | 14 | 0/22 |
| [76](s76/README.md) | 17782 | 100981 | 17 | 12/22 |
| [90](s90/README.md) | 21565 | 122539 | 20 | 10/22 |
| [100](s100/README.md) | 24796 | 140629 | 22 | 0/22 |

All 46 original ZIP member instances (six files at S18/34/50; seven at S62/76/90/100) are preserved byte-for-byte as regular Git files; each Git blob SHA matched its local original and each original ZIP internal manifest and integrity check passed. Terminal dice reproduced all 22 draws and arithmetic. ZIP wrappers themselves were not uploaded through the text/blob transfer; their original checksums are recorded below. No claim a newly zipped directory will reproduce the original ZIP byte stream. All transcript and dice prefixes verified. Run `cd s100 && sha256sum -c SHA256SUMS && python verify_dice.py` (macOS `shasum -a 256 -c SHA256SUMS`); likewise other checkpoints.

Original ZIP SHA256 (local conversation artifacts, not repository paths):
```
bced5732e97c81901f9dadde5d66a04a61fd7908f548bbc6388c16905e9a18cc  the-unflooded-vanilla-b-s18.zip
e4c0f0db876d3c435ec5863305cfe6d2388da7a62b9cc487dffef2dc0dab2a44  the-unflooded-vanilla-b-s34.zip
0ac0672a61c581f24b82723b15ae607f7a2b2f68360afe408c3f2693e818b6c3  the-unflooded-vanilla-b-s50.zip
f7305280c21df8d60684018889cb931d9a0b29ea330d59b55346d5f35ddaaa9c  the-unflooded-vanilla-b-s62.zip
9bfc45476e3bc8086ac43005d4622e02a3ab90c52755c3dcb36efbc6b349a7dd  the-unflooded-vanilla-b-s76.zip
c9b9203e721f1654e44e7786cbe61ba3a0a10b66b716247f9a522f53dff01038  the-unflooded-vanilla-b-s90.zip
e049a8459853ca7132da5bb8cf0715a5515c20efcf821933fbe5cd4afdbb2dcf  the-unflooded-vanilla-b-s100.zip
```

Final HP16/16 BP12/12 Injury0 Stress0 (peak22) Fear0 Weariness0 XP20; fictional Aug 23 18:00 to Sep 12 09:10, 19d15h10m. Voluntary departure. Do not mistake narrative divergence from [Arm C](../README.md) for error. Actual inference context/tokens/latency unmeasured. See [retrospective B/C continuity review](../vanilla-b-c-continuity-review.md). Keep original evidence frozen, never feed to fresh GM/player.
