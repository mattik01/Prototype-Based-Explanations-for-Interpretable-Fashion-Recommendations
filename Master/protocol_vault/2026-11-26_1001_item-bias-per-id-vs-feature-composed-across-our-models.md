---
date: 2026-11-26
time: "10:01"
phase: 4
---
# The item bias in our models: per item ID in fU, composed from features in fUfI, absent in fI — to be discussed in the thesis

**Direction (Matteo).** The thesis should discuss how the item bias manifests in our own models, either at the end of the combined-model chapter (`fufi-merge`) or in Hidden Effects (`hidden-effects`). Whether a feature-composed bias is also implemented for our models is open; if it is not, the difference is at least mentioned.

**How this came up.** Matteo reread the LightFM paper (Kula 2015, B5) and noticed that its bias is built differently from the one in the ProtoMF code. The LightFM baselines had been run without any bias. Since today the paper's bias is available for them as an option (`use_bias=1`; default off, so existing rows are unchanged).

## Two kinds of item bias

- **Bias per item ID** (the stock ProtoMF option). One number per item, learned from that item's own interactions. It says "this item is popular". An item that never appeared in training has nothing to learn from, so its number stays at zero.
- **LightFM's bias.** One number per feature, and an item's bias is the sum over its features, b_i = Σ_f b_f (Eq. 1 of the paper). It says "items of this department, this type and this colour tend to be popular". A new item has its features from the first day, so it gets a learned bias at once.

LightFM's bias is the per-ID bias generalised. If an item's only feature is its own ID, the two are the same. Once features are shared between items, the popularity signal carries over to items the model has never seen. The limit is that this is popularity of the feature class and not of the single item: two new items with the same features get the same bias.

The same holds for users in the paper (the user bias is a sum over user features). In our LightFM rows users have no feature besides their ID, so the user bias is one number per user. This matters little, because a user's bias adds the same amount to every item and cannot change that user's ranking.

## Matteo's question: does the implicit item bias of our feature-composed models do something similar?

The implicit item bias (term fixed for §2.3.4) comes from the "+1" of the shifted cosine on the user-prototype side. It adds the sum of the item's coordinates in user-prototype space to every score of that item, for every user alike. Whether it behaves like LightFM's bias depends on how those coordinates are built.

| Model | Where the item's coordinates come from | Implicit item bias | Reaches cold items |
|---|---|---|---|
| fI-ProtoMF | there are no user prototypes; the "+1" falls on the user | none (a constant per user, which cannot change a ranking) | not applicable |
| fU-ProtoMF | a free vector per item ID | yes, one number per item ID | no, the same weakness as the stock per-ID bias |
| fUfI-ProtoMF | a linear map of the composed item vector Σ_f e_f | yes, and it is a sum of one number per feature | yes |

## Why fUfI differs from fU although it inherits the mechanism

Matteo's objection: fUfI should simply inherit fU's implicit bias. It does. The mechanism is the same in both, the "+1" times the sum of the item's coordinates in user-prototype space. What differs is the thing being summed, and it changes in two steps, neither of which is in the bias itself.

1. **Change of host, from U-ProtoMF to UI-ProtoMF.** In fU the item is a free vector per item ID that lives directly in user-prototype space. In the UI host the item has its own embedding, and a linear map carries it into user-prototype space. On the plain UI-ProtoMF host that embedding is still per ID, so the bias is still per ID.
2. **Item composition, from fI.** In fUfI the per-ID item embedding is replaced by the sum of feature embeddings. The linear map has no offset. The sum of the mapped coordinates of Σ_f e_f therefore equals the sum, over features, of each feature's own mapped coordinates. In symbols: B_item(i) = 1ᵀ W q_i = Σ_f 1ᵀ W e_f, so each feature f carries the number β_f = 1ᵀ W e_f, and b_i = Σ_f β_f. That is LightFM's form.

In one sentence: fUfI takes the bias mechanism from fU and the item composition from fI, and together they give a feature-composed item bias that neither parent has alone. fU has the mechanism but a per-ID item; fI has the composed item but no item bias.

The same argument on the user side gives a user constant that is a weighted sum over the words of the user's history, the mirror of LightFM's user bias. It cannot change a ranking.

## Where fUfI's implicit bias still differs from LightFM's

- **It is not a free parameter.** β_f is the feature's embedding read along one learned direction (Wᵀ1). The bias therefore shares capacity with taste, whereas LightFM gives every feature a separate number for it.
- **It depends on the shifted cosine.** With the regular cosine on the user-prototype side the term disappears.
- **With ID rows, the split between the feature part and the ID part is a convention.** In the ids arm an item-ID row adds its own share, which for cold items is imputed (warm mean) or dropped; the `_noid` arm carries the bias in its features alone.

## Consequences

- For fUfI nothing needs implementing: the effect is already inside its cold rows.
- fI is the one model where a feature-composed bias would be a real addition. Today's code change does not provide it: fI with `use_bias=1` still gets the per-ID bias. The seed is on record in the dc01 design document ("Cold-inference amendments"), where the fleet was set to `use_bias=0`.
- fU's implicit item bias cannot be made cold-safe by composition, because its item side has no features.

## Status of the evidence

All of the above follows from reading the code (`TwoRoleComposedExtractor`: one composed vector, a linear layer without offset; the fU branch of the factory: `Embedding(n_items, K_u)` on the item side). Nothing here was measured on a trained model in this session. The SC.8 read-out for fUfI (`Master/scripts/sc8_fufi_readout.py`, instrument E) already splits B_item into a word part and an ID part, and instrument A relates it to train popularity; those are scrutiny-phase measurements and not thesis numbers. A statement in the thesis about how much popularity the feature-composed bias carries, or what it is worth on cold items, needs its own measurement.

Related: [[2026-08-17_1128_shifted-cosine-baseline-asymmetry-popularity-channel]] (the "+1" and the side asymmetry), [[2026-07-11_1556_bias-channel-popularity-prototype-interpretability]], [[2026-07-12_0006_id-twins-popularity-braid-cold-eval]]. Toy check of the LightFM bias option: `Master/temp/dc_checks/s0/t16_lightfm_kula_bias.py`.

[[phase-4]] [[hidden-effects]] [[thesis-writing]] [[paper-understanding]] [[decisions]]
