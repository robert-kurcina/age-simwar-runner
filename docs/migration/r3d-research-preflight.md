# R3d — Narrative research relocation preflight

Baseline `05f4eacc63b6c5868d1c244d86910e41201c69f0` (#917 merged); tree `88a7db8bbcc48313a7953c7fa39cf40845025266`. [R3c migration audit](https://github.com/robert-kurcina/age-simwar-runner/actions/runs/49744468686) passed. Earlier R3b Tests run 49743916888 succeeded; R3b bundle 49743916903 and R3c Tests 49744468693/bundle 49744468761 were still running when inspected. Do not infer full regression qualification.

## Exact proposed move

The root `_research/` currently contains the shared policy README and 63 files under `_research/narrative/`. No `_research/strategic/` subtree exists. Move the Narrative subtree to `narrative/_research/`, retaining relative nesting and every original blob where possible. The [pinned move map](r3d-narrative-research-map.tsv) records 63 old/new paths, Git blob IDs and modes. No destination or case-folded destination collisions were found. This PR does not execute the moves or change source evidence.

The two root components swap order, preserving nesting depth: sibling links and links climbing to the repository root should continue to resolve unless they explicitly include the old subtree name. Check projected links rather than assume depth alone guarantees integrity. The existing research README contains historical hold wording; the active Narrative plan, not that README, governs research sequencing. At relocation, preserve the historical index as evidence and make the operative research navigation point at the canonical plan and shared research policy; document any intentional index-only change.

The two research reproducers were read: verify-va2-annex-affordances.py takes explicit historical runtime and private annex paths, and aiccm-qwen-2.1/replay.js takes an external AICCM path and requires a sibling transcript. Neither needs the old directory itself in the inspected source. Do not run the private annex reproducer or open the supplied ZIP merely for relocation; preserve exact blobs and original invocation provenance. External callers, source pins and dynamic references require review.

## Audit extension

The existing migration scanner now locates old/new research-path references in tracked text (including JS), and reports candidate Markdown links that touch the projected move: source, target, line, projected source and target, expected target, existence and review flag. This is a preview from the current checkout; it does not modify files, read retired content or interpret research as instructions. It is a simple inline and reference-definition link locator, not a full Markdown parser, fragment validator, URL checker or dynamic dependency proof. The path existence check includes directories; report pre-existing missing targets separately from introduced breaks. Links with titles or unusual markup can require manual review. Preserve historical links in frozen artifacts via pinned revisions and the migration map; update operative consumers and current navigation in the actual move PR. Do not duplicate the evidence at both locations.

## Next gate

Review the CI artifact before applying the map, particularly external incoming references, executable/config references, existing versus newly broken links, and links within the moved tree. Rebase active plans, governance, current research navigation and any executable consumers; preserve frozen evidence bytes and document historical path mapping. Verify identical moved blobs, intended link/index changes only, and full baseline/candidate Tests and extracted chat-bundle regression. Broader R1 ownership and R2 compatibility review remain open. No Strategic research directory is created until there is actual track-owned material to place there.
