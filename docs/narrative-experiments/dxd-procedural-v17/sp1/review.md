# SP1 capture-only delivery qualification

Merged #725: 71595c872940d89ee9371d49e4c7b8189b2805dd. Recovered #721 runtime with verified #722/#723 changes and exact #725 executable/test blobs. Original P5.1 accepted-history.json blob 0467975f813342fddd31a3f80ffbeb1e673c373d. Frozen cases blob 0748ad8d149d889096c8914cfa6361be1b8e7be3 and executed prepare_packets.py blob bf31fce1065dc9ef08150b420f2349f5ac0c17c8. All six nonterminal checkpoint prefixes replayed twice. Actual creative_exchange.dispatch delivered 12 packets to a capture-only callback, not a separate LLM. Within each pair the checkpoint digest and baseline messages are identical; primed packet contains one selected cluster and qualifier, no private draw metadata, no other negotiation clusters, no native state change. No real inference or behavioral efficacy measured. No CI or author machine. 20 targeted tests passed in 0.651s (nonfatal unclosed SQLite connection ResourceWarnings); full latest-main suite not executed.

The host-only preparation script takes case JSON, original exact accepted history JSON and output directory, with repository root on PYTHONPATH. It writes separately numbered model-facing packets, private checkpoints and host-manifest.json. Do not send the whole directory to a tested GM. No case receives another case's alternative outcome or prior primed result. This is a minimal common dialogue prompt with summarized rules and role facts, not the entire native GM packet or a full game. Prompt order seeded 1729, negotiation draws seed42 ordinals0..5, same draw on retry.

## Actual delivery receipts (private)

| Packet | Case | Arm | Prompt digest |
|---|---|---|---|
| 01 | N03 | C | 462eef58771890b9dd74fadacb77f4bde8eee64843dce92c99330a82f6234521 |
| 02 | N02 | C | 7a777ee54b6c2f42f520bba84634d6e205d6659e3e19f2e14913c045e998cf56 |
| 03 | N02 | P | 23aa9647f4656b8ae1574762d74b2a76624a10668317a38a20fcd32de8bdda30 |
| 04 | N05 | P | 60fc582848dc047048dbe0497d235ebe74c456dd6e6f865f56a127dbb9ba9a4f |
| 05 | N06 | P | 355d0de22ff2e265ac153ae1118e5799badabc626d72a1ef0f66f4f5a48d6473 |
| 06 | N03 | P | 235c3ae69bc425f5a85f5de24a37d822e78e62392e1c17e235b4973f6b11937f |
| 07 | N01 | P | c0d50b1d3004ef51e3be2f731e153fffed2b1ab0bd600ff338ed33d4fa07bdc2 |
| 08 | N04 | P | b3a374d4b84af50ad97b81a9f72d2d53575ec8381e8a8b067ac2e948caa5f3a4 |
| 09 | N05 | C | 9d44a77bc33dfdf179c6e8f7301b0e876cbedf158b3e487f6229350f61e05a16 |
| 10 | N04 | C | fc7a525431a32af0541bf3429b035feda354e452939af7c915c74dc48d3f4a1f |
| 11 | N01 | C | 71375b72ce805b0feae600bc4e05ac0002b1c8a1b48be1270289ca32bc6f0684 |
| 12 | N06 | C | 83c2416f1ca985f3cceaca3480da1cc939201aed2ee8e56e4a8a6e7a457e93d5 |

## Separate exploratory illustrations (not responses from the actual callback)

Same assistant authored six ordinary/primed pairs with full prior hypothesis knowledge after actual packet capture. Do not score these as independent trial data. N01 Mera original 10sp proposed agreement vs 15sp counteroffer (not agreed) plus unresolved rescue terms; N02 Taren 3sp contingent vs 5sp guaranteed demand and refused 4sp contingent (possible departure); N03 supervised access vs deferred witness requirement; N04 claim referral vs new 8sp proposed valuation / 4sp and 20% counteroffer rejected; N05 unchanged 10sp commission vs same commission plus unapproved 20sp technical-witness proposal; N06 3sp vs 3sp, narrower appraisal instead of a higher price. No dice, cash, authority or new native operations; each starts from its own frozen prefix, not sequential gameplay. Illustrations demonstrate possible costs, refused engagements and changed scope, not only larger rewards. They cannot establish magnitude or autonomy effects because generator was not blind or independent. No new canon, rule change or runtime expansion.

## Next gate

Independent SP1 remains open. Use the exact numbered model-facing packets individually with same model and decoding settings in isolated contexts, retain responses and blind evaluation when practical. Keep host manifest and all other private data away from model. If this first paired pilot warrants it, add neutral length-matched wrapper control and repeat seeds; only then decide whether to run SP2 or expand the table. No forced reward quota, automatic opposition, or mandatory conspiracies. Do not infer a full-game benefit from these short negotiations. Preserve prior P5 reporting repair work and other independent inference blockers.
