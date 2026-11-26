# Modifications Log

Tracks all original repo files modified from their upstream state.

## CLAUDE.md
- Added RULES section: temp file rule, protocol entry prompting rule, modifications log rule
- Added Branch Strategy, Naming Conventions, Reserved ft_type Values, Results Storage, Modification Map, H&M Data sections

## utilities/consts.py
- Changed `DATA_PATH` from hardcoded absolute path to relative `os.path.join` (machine-independent)
- Replaced hardcoded `WANDB_API_KEY` with file-based loading from `Master/sensitive/api_keys/wandb_key.txt`
- Added `import os`

## .gitignore
- Added (already existed with `__pycache__` rules; no new entries needed at root level)
- Added ignore rule for downloaded literature PDFs (`Master/literature/papers/**/*.pdf`, ~182 MB, re-fetchable)
- Added ignore rule for mirrored run checkpoints (`Master/experiments/results/**/*.pth`, ~326 MB; archived on LEO5 + local disk — run metadata stays in git, the pre-existing tracked canonical checkpoint is unaffected)
- Added ignore rule for explanation deep-dive checkpoints (`Master/experiments/expl_deep_dive/**/*.pth`, 40 files / ~624 MB; restored after the laptop move and byte-verified against LEO5 scratch 2026-10-26 — none were ever tracked)

## confs/hyper_params.py
- Added `debug_hyper_params` config with fixed tiny values for fast CPU smoke tests (embedding_dim=8, n_prototypes=3, 3 epochs, num_samples=1)

## start.py
- Added `debug` model choice that uses `debug_hyper_params`
- Fixed typo: `--multipl2erfve` → `--multiple` (accidental corruption of argparse flag name)
- Added `hm_full` and `hm_3_month` to dataset choices
- Added `hm_1_month` to dataset choices (V1 dev/judgment testbed)

## experiment_helper.py
- `start_hyper()` now respects optional `num_samples` key in config dict (falls back to global `NUM_SAMPLES`)
- Removed legacy `_metric/` prefix from `metric` and `metric_name` — newer Ray Tune no longer auto-prefixes reported metrics, causing silent hangs on metric validation
- Enhanced `WandbLoggerCallback` with console capture (`console: auto`), and `group` for grouping trials by model/dataset/seed

## experiment_helper.py (continued)
- Moved W&B metadata (model, dataset, group, tags) from environment variables to config dict (`_wandb_*` keys) — fixes incorrect tagging when `run_combo.py` chains multiple combos in the same process

## rec_sys/trainer.py
- Added `use_ray` flag (default=True) to `Trainer.__init__()` to allow standalone PyTorch training without Ray Tune
- Extracted `_report()` method that conditionally uses `ray.train.report()` or prints metrics locally
- `run()` now saves checkpoints via plain `torch.save()` when `use_ray=False`
- Ray import moved from top-level to inside `_report()` (lazy) so the module loads without Ray when not needed
- Fixed `_report()` local-print path crashing on non-numeric metric values (`eta_min=None` while improving) — only format floats with `:.4f`
- Added timing metrics to `run()`: epoch duration, elapsed time, ETA, patience counter, LR, and epoch number — all reported to W&B per epoch

## README.md
- Replaced original paper README with thesis-specific README that credits the upstream repo, describes the thesis goals (two contributions: the feature-grounding lineage and quantified interpretability), and documents the extended repository structure

## Master/scripts/gpu_graph.py
- Removed CSV logging logic (csv import, LOG_DIR, csv_file, csv_writer, all CSV writes); now purely a visual terminal tool with no file I/O

## utilities/explanations_utils.py
- Removed deprecated `square_distances=True` parameter from TSNE call (removed in scikit-learn 1.6)
- `tsne_plot` now infers save format from the file extension and saves at dpi=200 with tight bbox (was hardcoded `format='pdf'`) — explanation figures are now emitted as PNG
- `tsne_plot` gained `prototype_labels` (annotate prototype markers with derived names) and a `point_styles` seam (per-point feature-encoded glyphs; default unchanged uniform dots)
- `weight_visualization` gained `u_proto_labels`/`i_proto_labels` (prototype-name captions), a plain-language symbol legend for s/t̂/u* etc., and a minimum panel-width floor so the figure with fewer prototypes no longer collapses to an unreadable sliver
- `tsne_plot` prototype-label annotation now repels overlapping names via `adjustText` (optional dependency; graceful fallback to fixed-offset annotation when absent) with thin leader lines back to markers
- `weight_visualization` similarity-panel y-floor is no longer hardcoded to 0 (a shifted-cosine [0,2] assumption): under `cosine_type='standard'` similarities are legitimately negative and are no longer clipped; all-non-negative sims keep the historical 0 floor exactly (cosine-offset generalization, 2026-08-17 cosbias2x2 special experiments)

## utilities/consts.py (LEO5 migration)
- `DATA_PATH` now supports `PROTOMF_DATA_PATH` env var override (falls back to relative path)
- `WANDB_API_KEY` loading wrapped in try/except with `WANDB_API_KEY` env var fallback

## experiment_helper.py (LEO5 migration)
- Added explicit `ray.init()` with `RAY_TMPDIR` env var support before `tune.run()`
- Added `storage_path` to `tune.run()` via `RAY_RESULTS_DIR` env var (directs results to scratch on HPC)

## rec_sys/tester.py (LEO5 migration)
- Added `weights_only=True` to `torch.load()` for PyTorch 2.x compatibility

## utilities/consts.py (experiment results)
- Added `EXPERIMENT_RESULTS_PATH` with `PROTOMF_RESULTS_PATH` env var override (defaults to `Master/experiments/results/`)

## experiment_helper.py (experiment results)
- `start_hyper()` now returns a rich dict (test_metrics, val_metrics, best_config, checkpoint path, trial stats) instead of just test metrics
- `start_multiple_hyper()` updated to use `result['test_metrics']` from new return format

## Master/scripts/run_combo.py (experiment results)
- Added `_save_combo_results()`: creates structured results folder per combo with checkpoint, config, metrics JSONs, hardware log, and summary.md
- Added `_generate_summary()`: produces pre-formatted replication report table rows
- `run_single_combo()` now saves results automatically after each experiment

## confs/hyper_params.py (per-execution resource config)
- Removed `num_samples: 30` override from `proto_double_tie_chose_original_hyper_params` — all models now use the same default (100)

## experiment_helper.py (per-execution resource config)
- `start_hyper()` now accepts optional `resource_cfg` dict for per-execution overrides of gpu_per_trial, cpu_per_trial, num_samples, num_workers, grace_period, patience, optimizing_metric, and n_epochs
- `load_data()` now accepts `num_workers` parameter instead of reading global constant
- Execution-level overrides injected into config dict with `_` prefix keys for passthrough to trials

## rec_sys/trainer.py (per-execution resource config)
- `Trainer` now reads `_max_patience` and `_optimizing_metric` from config namespace (falls back to consts)

## Master/scripts/run_combo.py (per-execution resource config)
- Added CLI args: `--num-samples`, `--gpu-per-trial`, `--cpu-per-trial`, `--num-workers`, `--n-epochs`, `--grace-period`, `--patience`, `--wandb-mode`, `--optimizing-metric`
- Builds `resource_cfg` dict from CLI and passes through to `start_hyper()`

## experiment_helper.py (ASHA toggle + W&B tags)
- ASHA scheduler now conditional: `ASHAScheduler(grace_period) if asha else None`
- Extra W&B tags from `resource_cfg['wandb_tags']` merged into train and test wandb.init calls

## Master/scripts/run_combo.py (ASHA toggle + W&B tags)
- Added `--no-asha` flag to disable ASHA early stopping scheduler
- Added `--wandb-tag` repeatable flag for extra W&B tags

## slurm/run_combo.slurm (ASHA toggle + W&B tags + CPU override)
- Added `--no-asha`, `--wandb-tag`, `--cpus` flags with passthrough

## Master/docs/replication_report.md (Machine column)
- Added Machine column to GPU Benchmark table for time estimation across devices

## Master/scripts/gpu_sampler.py (process-scoped metrics)
- `query_system()` now measures only the current process tree (RSS + CPU% of self + children) instead of node-wide `psutil.virtual_memory()` / `psutil.cpu_percent()` — fixes inflated RAM/CPU numbers on shared HPC nodes

## rec_sys/protomf_dataset.py (PyTorch 2.x compat)
- `T_co` import: fallback to `typing.Any` when `torch.utils.data.dataset.T_co` is removed (PyTorch ≥ 2.5)

## Master/scripts/run_combo.py (explanations auto-invocation)
- Auto-invokes `utilities.explanations.pipeline.run_explanations_pipeline(results_dir)` after `_save_combo_results()` for explainable models (`item_proto`, `user_proto`, `user_item_proto`); wrapped in try/except so failures do not invalidate the training run
- Added `--skip-explanations` CLI flag (default off) to disable the auto-invocation

## utilities/consts.py (early-stopping min_delta)
- Added `MIN_DELTA_DEFAULTS` dict (per-metric defaults, 1e-4 for all `hit_ratio@K` / `ndcg@K`) and `MIN_DELTA_FALLBACK` (1e-4) for unknown metrics

## rec_sys/trainer.py (early-stopping min_delta)
- `Trainer` now reads `_min_delta` from config (default 0.0 → preserves original "any improvement" behavior when unset)
- Early-stopping comparison changed from `curr > best` to `curr > best + min_delta`; logs `min_delta` at init

## experiment_helper.py (early-stopping min_delta)
- `start_hyper()` resolves `min_delta` from `resource_cfg`; when omitted, falls back to `MIN_DELTA_DEFAULTS[optimizing_metric]` then `MIN_DELTA_FALLBACK`
- Injects `_min_delta` into config for trial passthrough; logs the resolved value

## utilities/utils.py (W&B hardening)
- Added `safe_wandb_init`, `safe_wandb_finish`, `safe_wandb_login` — observability must never abort a run; init/finish/login failures are caught and logged, training continues without W&B

## experiment_helper.py (concurrency/W&B hardening)
- All `wandb.init`/`finish`/`login` calls (train, test, aggregate phases) routed through `safe_wandb_*` so a W&B failure can never terminate a trial
- `start_hyper()` now raises a clear `RuntimeError` if 0 trials completed (all errored), instead of failing cryptically in `get_best_checkpoint` — makes total failure explicit

## rec_sys/trainer.py (W&B hardening)
- `_report()` W&B log guard broadened from `except ImportError` to `except Exception` — a mid-training online `wandb.log` network/comm error can no longer abort training

## Master/docs/replication_report.md (restructure)
- Restructured around LEO5 as the primary machine: scoped to amazon2014/ml-1m/hm_1_month, added a paper-free Run Results table, merged cluster runs into one hardware table, dropped the Smoke Test section, and parked out-of-scope rows (hm_3_month/hm_full/lfm2b) with their numbers in a bottom Appendix

---

# dc01 — `feature_item_proto` (feature-composed item factors under the double-tied prototype layer)

Adds a new feature-aware model variant per `Master/docs/design_candidates/dc01_feature_composed_factors.md`.
Correctness proofs: `Master/temp/dc_checks/dc01/` (unit t01–t08 + integration i01–i04, i06a; F=0 keystone i02).

## feature_extraction/feature_extractors.py (dc01 P1–P3)
- Added `FeatureEmbedding` (sum-of-feature-value embeddings, `q_i = Σ_f e_f`, optional ID feature; `feature_ids` is a non-persistent buffer)
- Added `FeatureEmbeddingW` (linear projection over a SHARED `FeatureEmbedding` instance — the dc01 tie)
- `PrototypeEmbedding.__init__` gained an optional `embedding_ext=None` kwarg; `None` reproduces the original behaviour bit-for-bit (golden test t03), a passed instance is used as-is

## feature_extraction/feature_extractor_factories.py (dc01 P4)
- Added `ft_type == 'feature_item_proto'` branch, cloned from `prototypes_double_tie`: user side byte-identical; item side replaces the free ID embedding with one shared `FeatureEmbedding` feeding both the item prototype branch and the item projection (tie = shared instance). Factory is the single owner that inits the shared table once

## rec_sys/trainer.py (dc01 P6)
- `_build_model` calls `inject_feature_ids(self.ft_ext_param, dataset.data_path)` before the factory (no-op for every other `ft_type`); builds the `feature_ids` tensor at build time, never serialized into the config

## rec_sys/tester.py (dc01 P6)
- Symmetric `inject_feature_ids` call in `_build_model` (feature_ids reconstructed at test time, since the buffer is non-persistent)

## confs/hyper_params.py (dc01 P5)
- Added `feature_item_proto_hyper_params` — mirrors `proto_double_tie_chose_original_hyper_params` (directly comparable to the user_item_proto baseline) plus item-side `use_id_feature=True` and a `feature_fields` spec (5 categorical H&M fields)

## start.py (dc01 P5)
- Added `feature_item_proto` to the `--model` argparse choices and the config-selection `elif` chain

## Master/scripts/run_combo.py (dc01 P5)
- Registered `feature_item_proto` in `MODEL_CONFIGS`; deliberately NOT added to `EXPLAINABLE_MODELS` yet (run with `--skip-explanations`; pipeline integration is deferred P9)

## New files (not upstream — added for dc01)
- `feature_extraction/feature_ids.py` — `build_feature_ids` (field-offset vocab + alignment guard) and `inject_feature_ids`
- `utilities/explanations/feature_readout.py` — intrinsic per-feature read-out (`per_feature_shares`, `global_prototype_profile`)
- `data/hm/price_band.py` — price-band decile helper (P7; full H&M regeneration gated)

## confs/hyper_params.py, start.py, Master/scripts/run_combo.py (dc01 ablations §3.6)
- Added two ablation configs (deepcopies of `feature_item_proto_hyper_params`, one knob each):
  `feature_item_proto_noid` (`use_id_feature=False` — feature-composition only, capped by the no-ID
  equivalence-class ceiling: 6,517 distinct 5-field tuples among 13,651 hm_1_month items) and
  `feature_item_proto_f0` (`feature_fields=[]` — reduces to user_item_proto, the exact isolating
  control). Registered in `start.py` choices/elif and `run_combo.py` `MODEL_CONFIGS`; `import copy`
  added to hyper_params.py.

## utilities/explanations/* (dc01 P9 — intrinsic explanations; previously deferred)
- `feature_item_proto` is now wired into the explanations pipeline; the existing visualizations
  (tsne, feature small-multiples, naming, top-k, weight-viz) run for it with item prototypes
  grounded INTRINSICALLY via `cos(e_f, p_k)` instead of post-hoc nearest items.
- New `accessor/feature_item_proto.py` (composed `item_embeddings()` = q_i; `feature_value_embeddings()`;
  `has_intrinsic_item_grounding`). New `naming.name_prototypes_intrinsic` + `intrinsic_naming_config`
  (scoring='cosine'); populate the same `ProtoFeatureProfile` so namer/plots are unchanged.
  `pipeline.py` adds `feature_item_proto` to its `EXPLAINABLE_MODELS` and routes item naming through
  the intrinsic source (outputs nest under `explanations/cosine/`); user side stays post-hoc.
  `loader.py` calls `inject_feature_ids`. Five explainers' `supports()` extended.
- NOTE: `run_combo.py`'s `EXPLAINABLE_MODELS` still excludes `feature_item_proto`, so training runs
  do NOT auto-generate explanations (kept fast); invoke the pipeline standalone on the dev checkpoint
  (`python -m utilities.explanations.pipeline --results-dir <dir>`). Flip that set to auto-enable.

---

# dc02 — `attr_item_proto` (attribute-space item prototypes, concept-bottleneck-anchored)

Adds a new feature-aware model variant per `Master/docs/design_candidates/dc02_attribute_space_prototypes.md`.
Correctness proofs: `Master/temp/dc_checks/dc02/` (unit t01–t08, t10 + integration i01–i06;
spec-equivalence keystone i02 pins the repo classes to the frozen `check_claims.py` toy mechanism
the 11 design-doc claims were verified on). Zero edits to existing class bodies in
`feature_extractors.py` — the dc01 suite rerun (incl. the t03 golden, bit-identical) is the
regression gate.

## feature_extraction/feature_extractors.py (dc02 P1, P3–P4, P6 — additions only)
- Added `AttributeLookup` (parameter-free multi-hot base: the item IS its observed x_i ∈ {0,1}^V;
  non-persistent buffer, float32)
- Added `AttributePrototypeEmbedding(PrototypeEmbedding)` (prototypes A ∈ R^{K×V} in attribute
  space via `embedding_dim=V`; forward mirrors the host with `effective_prototypes()`; inherits
  the host cosine/reg machinery — bitwise host-equivalent in base mode, t02). Carries the four
  §3.5 constraint knobs, config-gated and DEFAULT OFF: K1 softplus nonnegativity (state_dict key
  stays `prototypes`, stores Ã), K2 field-crispness entropy, K3 separation hinge (plain cos),
  K4 data pull over a per-step resampled subset (dedicated torch.Generator — global RNG untouched);
  K2–K4 hook `get_and_reset_loss()`
- Added `AttributeProjection` (bias-free Linear(V, L_u) over the SHARED `AttributeLookup` — the tie)

## feature_extraction/feature_ids.py (dc02 P2)
- Added `build_attr_multi_hot` (multi-hot (n_items, V) + `field_offsets` + column (field, value)
  names; same lexicographic field-offset vocab convention as `build_feature_ids`; guards:
  item_id coverage, NaN cells, exactly one value per field)
- `inject_feature_ids` gained an `attr_item_proto` branch (same non-mutating shallow-copy
  discipline; injects `attr_multi_hot`/`n_attr_values`/`field_offsets`; config keeps only the
  lightweight `attr_fields` spec). No trainer/tester/loader edits needed — they already call it

## feature_extraction/feature_extractor_factories.py (dc02 P5)
- Added `ft_type == 'attr_item_proto'` branch, cloned from `prototypes_double_tie`: user side
  byte-identical (weight-tied CF); item side has NO per-item parameters — one shared
  `AttributeLookup` feeds `AttributePrototypeEmbedding` + `AttributeProjection`
  (`ConcatenateFeatureExtractors(..., invert=True)`). Requires `use_bias=0` (bottleneck side
  channel, §3.5(e)) — the `base_param` default
- Alignment guard `attr_multi_hot.shape[0] == n_items` (mirrors dc01's `FeatureEmbedding` assert):
  a stale/mismatched `item_features.csv` (split regenerated, item_ids.csv changed) would otherwise
  build silently and train/evaluate/explain every item with a DIFFERENT article's attributes

## confs/hyper_params.py (dc02 P7)
- Added `attr_item_proto_hyper_params` (user side mirrors `proto_double_tie_chose_original_...`;
  item side: `attr_fields` = all 9 H&M categorical columns → V=534 on hm_3_month, no item
  embedding_dim/max_norm, 7 knob keys default-off), `attr_item_proto_debug_hyper_params`
  (fixed tiny single-trial CPU smoke) and `attr_item_proto_debug_knobs_hyper_params`
  (deepcopy, all four knobs on at small weights)

## start.py (dc02 P7)
- Added `attr_item_proto`, `attr_item_proto_debug`, `attr_item_proto_debug_knobs` to the
  `--model` choices and the config-selection `elif` chain (+ imports)

## Master/scripts/run_combo.py (dc02 P7)
- Registered the three configs in `MODEL_CONFIGS`; `EXPLAINABLE_MODELS` deliberately untouched
  (auto-explanations stay opt-in, mirroring dc01 — run with `--skip-explanations` and invoke the
  pipeline standalone)

## utilities/explanations/* (dc02 P9 — intrinsic read-out)
- New `attr_readout.py`: exact per-attribute shares A_kv/(√F‖a_k‖) (sum bitwise to t*−1),
  item-discriminating contributions û·(t*−1) + disclosed user-constant Σû (§3.4 amendment),
  exact score decomposition, `prototype_attr_profile` (top values per field off A / W_t),
  `per_field_mass` (single-field-collapse diagnostic, §3.5(c))
- New `accessor/attr_item_proto.py` (`item_prototypes()` = EFFECTIVE A; `item_embeddings()` = X;
  `attr_share_matrix()`; `user_prototype_attr_profiles()` = W_t rows;
  `has_attr_space_prototypes` routing flag); registered in `accessor/__init__.py`
- `naming/namer.py`: extracted the shared back half of `name_prototypes_intrinsic` into
  `name_prototypes_from_score_matrix` (dc01's function now computes cos and delegates —
  behavior preserved, dc01 t10 reruns green); `naming/config.py`: added `attr_naming_config`
  (scoring='attr', share-unit min_score=0.02 — dc01's 0.30 cosine floor is wrong units here);
  `naming/__init__.py` exports both
- `pipeline.py`: `attr_item_proto` added to `EXPLAINABLE_MODELS`; attr route (reads `attr_fields`,
  names item prototypes from the exact-share matrix, artifacts nest under `explanations/attr/`)
  checked BEFORE the dc01 intrinsic route; user side stays post-hoc
- FOUR explainers' `supports()` extended (tsne, top_k_items, naming, feature_small_multiples).
  `weight_viz` deliberately NOT extended: its shared `weight_visualization` util renders per-item
  bars û_k·t*_k, folding the ranking-irrelevant user-constant Σû (shifted-cosine +1) into per-item
  numbers — the misleading attribution the design doc §3.4 amendment forbids; the amendment-correct
  rendering û_k·(t*_k−1) with Σû disclosed separately is produced by `readout_demo.py` /
  `readout_artifact.py` instead

## New files (not upstream — added for dc02)
- `utilities/explanations/attr_readout.py`, `utilities/explanations/accessor/attr_item_proto.py`
- `Master/temp/dc02_attr_item_proto_implementation_plan.md` (condensed plan)
- `Master/temp/dc_checks/dc02/{_harness.py, t01–t08, t10, i01–i06, readout_demo.py,
  readout_artifact.py, smoke_train.py}` (claims_spec.md / check_claims.py were pre-existing,
  frozen)
- NOTE (environment, discovered during P11): `experiment_helper.py` targets the Ray 2.x API
  (`ray.tune.search`) per the LEO5 migration, while the local laptop env has Ray 1.6.0 — so
  start.py/run_combo.py cannot run locally for ANY model (pre-existing mismatch, not dc02).
  `smoke_train.py` is the ray-free local harness (Trainer(use_ray=False) + Tester), assembling
  the run_combo-style results dir the pipeline/demo consume

# S0-build — foundation fixes (Scrutiny Protocol S0)

## utilities/eval.py (S0-build A)
- `Evaluator`: aggregated metrics now divide by the COUNTED number of evaluated rows instead of
  blindly by `n_users`; the count is asserted against the declared expectation (constructor arg
  `n_users`, now optional — None skips the check). Bit-identical while rows == n_users (holds on
  all four in-scope datasets). Why: findings ledger F-S0-03.

## feature_extraction/feature_ids.py (S0-build B)
- `build_feature_ids`: NaN guard added (raise on NaN/missing cells) symmetric with
  `build_attr_multi_hot` — previously `astype(str)` would silently encode NaN as a legitimate
  `'nan'` vocab value. No behavior change on current data (V1 has 0 NaN cells). Why: findings
  ledger F-S0-06.

## feature_extraction/feature_extractor_factories.py (S0-build C)
- New `ft_type == 'lightfm'` branch: user = plain `Embedding`, item = `FeatureEmbedding`
  (pure reuse of dc01-tested classes; no new module). Why: S0.4 CBF baseline spec.

## feature_extraction/feature_ids.py (S0-build C)
- `inject_feature_ids`: `'lightfm'` added to the feature_ids injection guard (same
  non-mutating copy discipline as `feature_item_proto`).

## confs/hyper_params.py (S0-build C)
- `lightfm_tags_ids_hyper_params` / `lightfm_tags_hyper_params`: mirror `mf_hyper_params`'
  search space exactly + canonical 5-field set + `use_id_feature` fork.

## start.py (S0-build C)
- Registered model names `lightfm_tags`, `lightfm_tags_ids`.

## Master/scripts/run_combo.py (S0-build C)
- `MODEL_CONFIGS` entries for `lightfm_tags`, `lightfm_tags_ids`.

## CLAUDE.md (S0-build C)
- `lightfm` added to the reserved `ft_type` list.

## rec_sys/protomf_dataset.py (S0-build D)
- `ProtoRecDataset`: (a) training-split negative sampling excludes the cold set when the data
  dir carries `cold_items.csv` (S0.3 leakage item 6; eval splits keep the full catalog);
  (b) val/test one-row-per-user invariant enforced at load (fatal on canonical splits, relaxed
  on the marked cold variant — F-S0-03). New `ColdTestDataset` class: cold rows with
  cold-pool/full-catalog negative sampling and canonical-consumption exclusion, seeded RNG.

## rec_sys/trainer.py + rec_sys/tester.py (S0-build D)
- `Evaluator` expectation changed from `n_users` to the dataset's declared eval-row count
  (`coo_matrix.nnz`) — identical on canonical splits (invariant checked in the dataset), correct
  automatically on the cold variant. Why: F-S0-03 / S0.3 §3.

## start.py + Master/scripts/run_combo.py (S0-build D)
- Dataset `hm_1_month_cold` registered. run_combo gains `--retrain-config <config.json>`: the
  S0.3 §6 single-config retrain convention (fixed config, num_samples=1, no search; device
  re-detected on the host).

## .gitignore (S0-build D)
- `data/hm_1_month_cold/` split artifacts ignored (derived data, reproducible via the committed
  generator).

## New files (not upstream — added for S0-build)
- `data/hm/make_cold_variant.py` — deterministic cold-variant generator (S0.3 §2)
- `utilities/cold_eval.py` — cold-eval runner: warm/cold-vs-cold/cold-vs-all, decile slices,
  per-item bootstrap CIs, attr-kNN fallback, tie-block diagnostic, popularity reference,
  use_bias refusal (S0.3 §§3–6)
- `Master/scripts/stratified_readout.py` — D4 user-history/item-popularity stratified readout
- `Master/temp/dc_checks/s0/{_harness.py, t01–t05, i01–i02}` — the S0-build test suite

## CLAUDE.md (S0-build, image-set caveat)
- "Known issue: image set may be incomplete" replaced with the verified resolution: the Kaggle
  zip's central directory holds 105,100 images in 86 subdirs 010–095; the local set matches
  exactly — complete. Why: S0.6 precondition verification (S0-build session).

## rec_sys/protomf_dataset.py (S0.7 gate fix)
- On marked cold-variant dirs, val/test negative sampling additionally excludes the user's
  removed cold purchases (`cold_test.csv` folded into the exclusion CSR; positives untouched;
  canonical datasets unaffected). Why: findings ledger F-S0-09.

## feature_extraction/feature_extractor_factories.py (dc01 SC.3 re-run — fI re-host)
- `feature_item_proto` factory branch re-pointed from the UI double-tie to the I-ProtoMF host:
  item = `PrototypeEmbedding(embedding_ext=FeatureEmbedding)` (verbatim item branch), user =
  plain `Embedding(n_users, K_t)` via the host 'prototypes' Item-Proto path; the Concatenate
  wrappers, `FeatureEmbeddingW` projection and user-prototype branch leave the live surface
  (code stays in git history; `FeatureEmbeddingW` class kept for the fUfI merge stage). Factory
  remains the single owner initializing the feature table. Guards: user branch must be
  `'embedding'`; `use_weight_matrix` must be off. Why: dc01 host redirection (dossier
  "⟳ HOST REDIRECTION" + SC.3 re-run), re-host amendment cycle af78508.

## confs/hyper_params.py (dc01 SC.3 re-run — fI re-host)
- `feature_item_proto_hyper_params` re-shaped to mirror `item_proto_chose_original_hyper_params`
  exactly (user side → plain `{'ft_type': 'embedding'}`); item side unchanged (canonical 5
  fields + `use_id_feature`). `_f0` ablation comment re-anchored: F=0+ID now reduces to
  `item_proto` (keystone i02′, bit-identical). Why: dc01 host redirection, SC.3 re-run note 3.

## feature_extraction/feature_extractors.py (dc05 build)
- Added `HistoryFeatureEmbedding` (sibling of `FeatureEmbedding`): user represented as the
  weighted sum of their train-basket attribute-word embeddings (padded non-persistent
  `hist_value_ids`/`hist_weights` buffers, mean-normalized weights, optional per-user ID row
  at offset `n_features + u`). Why: dc05 fU-ProtoMF (`feature_user_proto`), design doc §3.2.

## feature_extraction/feature_extractor_factories.py (dc05 build)
- Added `feature_user_proto` factory branch: mirrors the host 'prototypes' User-Proto shape
  with the free user embedding replaced by `HistoryFeatureEmbedding` feeding an unchanged
  `PrototypeEmbedding`; item = free `Embedding(n_items, K_u)`; factory single-owner-inits the
  history word table (F-DC01-10 pattern). Guards: item branch must be `'embedding'`,
  `use_weight_matrix` off, payload injected. Why: dc05 design doc §3.2.

## confs/hyper_params.py (dc05 build)
- Added `feature_user_proto_hyper_params` (mirrors `user_proto_chose_original_hyper_params`
  exactly + user-side `use_id_feature`/`feature_fields`), `_noid` ablation (fixed flag, never
  searched — C7/F-DC01-01), and `_debug` fixed tiny CPU-smoke config. Why: dc05 design doc §3.6.

## start.py (dc05 build)
- Registered `feature_user_proto`, `feature_user_proto_noid`, `feature_user_proto_debug` in the
  model choices + config dispatch. Why: dc05 build.

## feature_extraction/feature_extractors.py (S0-build extension, component a)
- `FeatureEmbedding` gains an optional weighted-bag layout: new `feature_weights` constructor
  arg (non-persistent buffer, same shape as `feature_ids`); forward becomes a weighted sum
  `Σ w·e_token` when weights are given (1.0 real / 0.0 padding slots), with the ID column
  concatenated before the reduction so the padding-free all-ones case is bit-identical to the
  fixed path (keystone `dc_checks/s0/t07`). `feature_weights=None` (default) preserves the
  original fixed one-value-per-field path byte-identically. Why: charter C5 ml-1m amendment —
  variable-size indicator bags (genres + Tag-Genome tags @0.8) are LightFM's native input form.

## experiment_helper.py (S0-build extension, component c)
- `start_hyper` resolves the `'canonical'` feature-fields sentinel per dataset
  (`resolve_feature_fields_in_conf`) right after setting `data_path`, BEFORE Ray serializes the
  conf — so trial configs / config.json / C8 manifests record the resolved literal list + layout.
  Why: charter C5 amendment makes the canonical field set per-dataset.

## confs/hyper_params.py (S0-build extension, component c)
- The four hardcoded H&M 5-field lists (fI, fU, fU_debug, lightfm_tags_ids) replaced by the
  `'feature_fields': 'canonical'` sentinel (single source of truth:
  `feature_ids.CANONICAL_FEATURE_FIELDS`); the F=0 ablation keeps its literal `[]` (bypasses
  resolution). Comments updated. Why: charter C5 per-dataset canonical sets.

## feature_extraction/feature_extractor_factories.py (S0-build extension, component c)
- fI and lightfm branches pass an optional injected `feature_weights` through to
  `FeatureEmbedding` (bag layout; absent = original fixed path). Why: ml-1m bags reach the
  item-side models.

## start.py (S0-build extension, component e)
- Registered `ml-1m_cold` in the dataset choices. Why: S0.3 addendum A2.4.

## .gitignore (S0-build extension, component e)
- Added `data/ml-1m_cold/` artifact lines (mirrors the hm_1_month_cold entries). Why: the
  variant is generated data, reproducible from the committed generator + seed.

## feature_extraction/feature_extractors.py (dc05 SC.4)
- `HistoryFeatureEmbedding` docstring: recorded the F=0/max_norm padding-alias corner
  (padding id 0 aliases user 0's ID row when n_features=0; renorm-clamp perturbation under
  max_norm; unreachable in committed configs; re-verify obligation). Why: F-DC05-17
  (document-only disposition of the SC.4 black-box auditor's P5).

## feature_extraction/feature_extractor_factories.py (dc05 SC.8)
- New `ft_type 'lightfm_hist'` branch: bare `HistoryFeatureEmbedding` user × plain `Embedding`
  item, plain dot score, no prototype machinery (RecSys-owned init). Why: F-DC05-21 (dc05 S1
  decoupled control, full-suite gate decision 2026-08-20).

## confs/hyper_params.py (dc05 SC.8)
- Added `lightfm_hist_hyper_params` / `lightfm_hist_ids_hyper_params` (search space mirrors
  mf/lightfm exactly; canonical feature sentinel on the USER side; explicit `use_id_feature`).
  Why: F-DC05-21.

## start.py (dc05 SC.8)
- Registered `lightfm_hist` / `lightfm_hist_ids` in the model choices + config mapping.
  Why: F-DC05-21.

## feature_extraction/feature_extractors.py (dc06 build)
- `FeatureEmbedding`: dc06 fI′ knobs — `center_fields`/`center_mode`/`center_detach`
  (per-field-mean centring of metadata summands in forward, both layouts; `field_probs`/
  `field_index` non-persistent buffers), `metadata_scale` (α-control constant), and
  `gauge_snap()` (A11 post-step projection of metadata rows onto the μ=0 slice). Defaults
  off = dc01 behaviour byte-identical. Why: dc06 design doc §3.1–§3.4.

## feature_extraction/feature_extractor_factories.py (dc06 build)
- `feature_item_proto` branch: threads the dc06 knobs + injected `field_index`/`item_weights`
  into the `FeatureEmbedding` construction (defaults preserve dc01). Why: dc06 §3.1.

## rec_sys/trainer.py (dc06 build)
- Cached `_gauge_snap_modules` at init; after each `optimizer.step()` calls `gauge_snap()` on
  centred `FeatureEmbedding`s (empty list → no-op for every other model). Why: dc06 A11.

## confs/hyper_params.py (dc06 build)
- Added `feature_item_proto_c` / `_c_noid` / `_c_noid_iw` / `_alpha` configs (fI search space
  verbatim, only the dc06 knobs changed; α placeholder set at queue time). Why: dc06 §6 run set.

## start.py (dc06 build)
- Registered the four dc06 model names in choices + config mapping. Why: dc06 §6.

## feature_extraction/feature_extractors.py (dc06 fix, post-smoke 7575510)
- Centring correction moved from per-token to item level (`field_weight_totals` buffer,
  `Σ w·(e−μ) = Σ w·e − W_i @ M` by linearity — exact, t02 V2/V4): the per-token form
  materialized ~1 GB (B,N,D_max,d) temporaries on ml-1m bags and thrashed the A30
  allocator (smoke 7575510 TIMEOUT, epochs degrading 30s → 50min). Why: dc06 wave.

## Master/scripts/run_combo.py (results-folder naming by search budget, 2026-09-07)
- Added `results_folder_name(model, dataset, seed, num_samples)`: runs with a larger search budget than the dev profile (30 trials) get an explicit `_n{num_samples}` suffix (e.g. `feature_item_proto_ml-1m_s38210573_n100`); dev-tier hyperopts and single-config retrains keep the bare historical name. Used for the results dir, the RUN_OK check and the GPU log name. Motivation: on 2026-08-24/25 five 100-trial ml-1m runs silently overwrote their 30-trial fleet folders on LEO5.

## feature_extraction/feature_extractors.py (leave-one-out pooling, P5 hygiene, 2026-09-08)
- `HistoryFeatureEmbedding`: optional leave-one-out payload (`item_token_ids`, `item_token_w`, `hist_sizes`, non-persistent buffers) and `loo_pooling` flag (default on when the payload is present); `forward(o_idxs, pos_i_idxs=None)` in TRAINING mode removes the scored positive's own attribute words from the composition and re-means over the |H_u|−1 remaining purchases (exact zero metadata mass for a single-purchase user); eval mode / calls without the positive are unchanged. `PrototypeEmbedding.forward` now passes extractor kwargs through to `embedding_ext` (bare call kept bit-identical) and exposes `supports_loo`. Why: the history buffers are built from the full train file and every training positive is a train pair, so the positive's words were inside q_u at train time and never at val/test (FISM set-minus-i mismatch; ≈15 % of the per-pair metadata mass on hm_1_month, ≈1 % on ml-1m).

## rec_sys/rec_sys.py (leave-one-out pooling, 2026-09-08)
- `RecSys.forward`: in training mode, when the user extractor reports `supports_loo`, the positive item (column 0 of `i_idxs`) is handed to the user extractor as `pos_i_idxs`; all other extractors and eval mode take the original call. Why: see feature_extractors.py entry.

## feature_extraction/feature_extractor_factories.py (leave-one-out pooling, 2026-09-08)
- Added `_loo_kwargs(user_param)`; the `feature_user_proto` and `lightfm_hist` branches forward the injected leave-one-out payload and the `loo_pooling` config knob to `HistoryFeatureEmbedding` (hand-built params without the payload fall back to the pre-fix composition). Why: see feature_extractors.py entry.

## confs/hyper_params.py (leave-one-out pooling, 2026-09-08)
- Explicit `'loo_pooling': True` on the user side of `feature_user_proto`, `_noid`, `_debug`, `lightfm_hist`, `lightfm_hist_ids` so `config.json` records the hygiene state of every run. Why: provenance — pre-2026-09-08 fU / lightfm_hist rows were trained without it.

## feature_extraction/feature_extractors.py (dc07 membership similarity, 2026-09-08)
- `PrototypeEmbedding`: two new `cosine_type` values, `'softmax'` (m = softmax(⟨q,P⟩/τ), a membership distribution over the K prototypes) and `'sigmoid'` (m_l = σ(⟨q,p_l⟩/τ + b_l), learned per-prototype bias `membership_bias`, init 0, constructed LAST to keep the golden-pinned RNG order); new keyword-only-in-practice parameter `temperature` (τ > 0, after `embedding_ext`, default 1.0, inert for the cosine family); `forward` dispatches on `membership_mode`, the cosine path is byte-identical; membership-native `'soft'`/`'incl'` regularisers (`_membership_entropy_reg_loss`, `_membership_inclusiveness_constraint`: single sum-normalisation, no second softmax) selected only in membership mode; `memberships(o_embed)` helper; build banner prints membership + τ. `AttributePrototypeEmbedding` refuses the membership family (cosine-only forward). Also fixed the stock error message for an unknown `reg_batch_type` (it referenced the not-yet-assigned `reg_batch_func` and raised AttributeError instead of ValueError). Why: dc07 — every non-composition defect of the lineage's prototype layer lives in the shifted-cosine read-out (collapse, +1 popularity channel, norm blindness, angle bottleneck vs a plain dot); the candidate changes only the similarity and keeps host, prototypes, score form and regulariser weights (requirements memo `Master/temp/dc07_membership_similarity_requirements_2026-09-08.md`).

## feature_extraction/feature_extractor_factories.py (dc07, 2026-09-08)
- `temperature` read from the prototype-side param dict (default 1.0) at the `feature_item_proto`, `feature_user_proto` and generic `prototypes` construction sites (the generic site keeps its all-positional stock call and appends `temperature=` as a keyword). The `attr_item_proto` site is unchanged (membership family refused there). Why: see feature_extractors.py entry.

## confs/hyper_params.py (dc07, 2026-09-08)
- `DC07_TAU_MIN = 0.1`, `DC07_TAU_MAX = 2.0` (pinned by `dc_checks/dc07/t03`: below the init-time uniform regime, one decade under the host hard-exit); `_dc07_arm()` deepcopy helper; eight configs differing from their cosine parents by exactly `cosine_type` + `temperature = tune.loguniform(τ_min, τ_max)`: `user_proto_sm`, `item_proto_sm`, `user_proto_sg`, `item_proto_sg`, `feature_item_proto_sm`, `feature_item_proto_noid_sm`, `feature_user_proto_sm`, `feature_user_proto_noid_sm`. Why: single-variable candidate — τ is the only new search dimension.

## start.py (dc07, 2026-09-08)
- The eight dc07 arms added to the `--model` choices and the elif chain. Why: registry parity with `run_combo.MODEL_CONFIGS` (pinned by `dc_checks/dc07/t05`).

## Master/scripts/run_combo.py (dc07, 2026-09-08)
- The eight dc07 arms imported and registered in `MODEL_CONFIGS`; NOT in `EXPLAINABLE_MODELS` (the breakdown renderer refuses non-affine cosine_types). Why: see start.py entry.

## utilities/explanations/attr_readout.py (dc07 guard, 2026-09-08)
- `activation_from_shares`, `item_discriminating_contributions`, `user_constant`, `score_decomposition` take `cosine_type='shifted'` and raise `ValueError` for anything else (`_require_shifted`). Why: every formula hardcodes the +1; under a membership read-out it would silently mis-attribute.

## utilities/explanations/breakdown.py, accessor/base.py, history_readout.py (dc07 disclosures, 2026-09-08)
- Comments/docstrings only: `_COSINE_AFFINE` deliberately has no membership entry (log-odds is the membership analogue, stage-2 renderer); `_shifted_cosine_sim` ranking-by-cos ≠ the model's ranking-by-dot under membership modes (disclosed, not changed). Why: the affine assumption is now a documented boundary, not an implicit one.

## Master/scripts/id_row_probe.py (dc07 guard, 2026-09-08)
- Activation `A = c + a·cos` under the run's own `cosine_type` (was hardcoded `1 + cos`); refuses the membership family. Why: silent-wrong site under a new read-out.

## Master/scripts/sc8_fu_geometry_readout.py (dc07 generalisation, 2026-09-08)
- Activations computed by `_act(Q)` under the run's own similarity: `a·cos + c` for the cosine family (was hardcoded `1 + cos` at four sites — `standard`/`shifted_and_div` runs were silently misreported), the recomputed membership (P, τ, b from the checkpoint) for softmax/sigmoid; spectrum centred at `c` / `1/K` / `0.5`; section C keeps B(t) for cosine runs and reports the dc07 popularity-rediscovery detector (top-prototype score share over top-10, mean membership vector, modal-prototype share, membership entropy) for membership runs; `similarity` block in the JSON and md header. Shifted-cosine numbers are unchanged. Why: stage-1 read-out on dc07 checkpoints.

## feature_extraction/feature_extractors.py (dc08, 2026-09-09)
- `HistoryFeatureEmbedding` gains `n_history_rows`, `history_row_weight` (λ_y, informational) and `freeze_history_rows`; the embedding table becomes `[words: n_features] ++ [item identity rows: n_history_rows] ++ [user rows]` and the user-ID row is now indexed by the new `id_row_offset` property instead of `n_features`. `is_history_row(code)` marks the unnameable block for the read-outs. `freeze_history_rows` masks the identity block's gradient via a weight hook (5b A2 capacity control) — one shared table, so `requires_grad=False` is not an option. Why: dc08 item-identity history rows; the forward pass itself is unchanged because an identity row is just another slot of the existing bag.

## feature_extraction/feature_extractors.py (dc08 A10 — flat pooling, 2026-09-09)
- `HistoryFeatureEmbedding` gains `pooling` ∈ {`padded` (default, unchanged), `bag`, `auto`} and `pooling_auto_threshold` (256). In `bag` mode the padded `(N, D_max)` buffers are replaced at build time by a flat CSR view (`flat_ids`/`flat_w`/`row_ptr`) and `_pool_bag()` pools via `F.embedding_bag(mode='sum', per_sample_weights=…)` over a ragged gather — same slots, same weights, but the `(B, D_max, d)` autograd intermediate is never materialised. New `user_slots(o_idx)` accessor makes the read-outs layout-agnostic. Why: dc08's identity slots widen the bag by max_u |H_u|, which is negligible on H&M (D_max ≈ 201, stays padded under `auto`) but ~2,300 columns on ml-1m — a 471 MB retained intermediate at B=512/d=100, 82% of it padding. Measured 25× faster, compositions agree to 5e-7 (`dc_checks/dc08/t03`, `t04`).

## feature_extraction/feature_extractor_factories.py (dc08, 2026-09-09)
- New `_dc08_kwargs(user_param)` helper (mirrors `_loo_kwargs`) passing `n_history_rows` / `freeze_history_rows` / `history_row_weight` / `history_pooling` / `history_pooling_threshold` into both `HistoryFeatureEmbedding` construction sites (`feature_user_proto` and `lightfm_hist`). Absent keys default to the dc05 behaviour, so existing configs are untouched. Why: registry-free wiring of the dc08 knobs.

## confs/hyper_params.py (dc08, 2026-09-09)
- Five configs: `feature_user_proto_itemid` (arm D), `feature_user_proto_noid_itemid` (arm C — the reporting arm), `feature_user_proto_noid_itemid_frozen` (5b A2 capacity control), `lightfm_hist_itemid` and `lightfm_hist_ids_itemid` (the dot half of the 5b-A6 paired 2×2). All are deepcopies of their dc05 parents differing only by `history_id_rows` / `history_row_weight` / `history_pooling='auto'` / `freeze_history_rows` — never searched flags. Why: single-variable arms; the dc05 rows keep byte-identical search spaces.

## start.py (dc08, 2026-09-09)
- The five dc08 arms added to the `--model` choices and the elif chain. Why: registry parity with `run_combo.MODEL_CONFIGS`.

## Master/scripts/run_combo.py (dc08, 2026-09-09)
- The five dc08 arms imported and registered in `MODEL_CONFIGS`. Why: see start.py entry.

## feature_extraction/feature_extractors.py (dc09 SC.3, 2026-10-26)
- `FeatureEmbedding` / `HistoryFeatureEmbedding`: optional `embedding_layer=` (a factory-owned table borrowed, never re-initialised; `owns_table` flag) and, on the history side, `id_block_offset` (folded into `id_row_offset`). `PrototypeEmbedding.sim_from_embed` split out of `forward` (no parameter, no RNG draw). New `TwoRoleComposedExtractor` (one composed vector read in the UI host's cosine and linear roles). Defaults leave every existing path bitwise unchanged (dc_checks/dc09 t03 vs the pre-change golden). Finding: F-DC09-01.

## feature_extraction/feature_extractor_factories.py (dc09 SC.3, 2026-10-26)
- New `feature_user_item_proto` branch (fUfI-ProtoMF): both compositions under the double tie, one shared `[words; item IDs; user IDs]` table or two owned tables (`share_word_table`), config never mutated. Finding: F-DC09-01.
- (dc09 SC.4, 2026-10-27) The branch also asserts identical `feature_fields` / `feature_layout` on both sides (not only equal counts) and rejects `normalize_composed`, the unbuilt length-ablation control (dc_checks/dc09 t11).
- (dc09 SC.3 re-run, 2026-10-27) New `lightfm_tags_hist` branch — dc09's two-sided decoupled control: history-composed user × feature-composed item under a plain dot, no prototypes; word table exactly as fUfI's (`share_word_table`, default shared); configs never mutated (dc_checks/dc09 t12).

## confs/hyper_params.py (dc09 SC.3, 2026-10-26)
- Four configs `feature_user_item_proto` (+ `_noid`, `_sep`, `_noid_sep`): the UI host search space verbatim plus the declared per-side additions (dc_checks/dc09 t04).

## start.py (dc09 SC.3, 2026-10-26)
- The four dc09 arms added to the `--model` choices and the elif chain (registry parity with `run_combo.MODEL_CONFIGS`).

## confs/hyper_params.py + start.py (dc09 SC.3 re-run, 2026-10-27)
- Configs `lightfm_tags_hist` / `lightfm_tags_hist_ids` (search space of the lightfm / lightfm_hist rows; ID rows off / on on both sides; shared word table) and their `start.py` registration (dc_checks/dc09 t12).
- `_sep` twins `lightfm_tags_hist_sep` / `lightfm_tags_hist_ids_sep` (`share_word_table=False`; the control of fUfI's `_sep` arms, SC.6 gate decision 2 — registered, run only if a `_sep` arm wins) and their `start.py` registration (t12).

## rec_sys/protomf_dataset.py (exact fast negative sampler, 2026-10-27)
- `ProtoRecDataset`: `pop^0.75` computed once in `load_data` instead of once per sample, and the per-sample `np.random.choice(n_items, n_neg, replace=False, p=p)` replaced by numpy's own algorithm for that call without its input-validation passes (`_choice` / `_sample_exact`). Same global-RNG draws, same arithmetic → bit-identical negatives on every split (dc_checks/s0 t15: full epochs, per sample and through the DataLoader, hm_1_month / ml-1m / hm_1_month_cold); 2.1–2.5× faster per sample. A construction-time self-check (`_check_exact_sampler`, RNG state saved and restored) falls back to `np.random.choice` if a numpy release ever changes the algorithm. Why: the sampler bounds every model's epoch (dc09 SC.4 profile: ~135 s of a 135 s hm epoch).

## feature_extraction/feature_extractors.py (cosine_matmul switch, 2026-11-12)
- `PrototypeEmbedding`: new trailing keyword `cosine_matmul=False`. When on, `sim_from_embed` computes the cosine as `normalize(o) @ normalize(P).T` (then the `cosine_type`'s affine map) instead of the broadcasting `nn.CosineSimilarity`, so the (..., K, d) temporary is never built. No parameter, no RNG draw; default off leaves every path bitwise unchanged (all 93 dc_checks scripts give identical verdicts before and after; on vs off agree to float rounding, dc_checks/cosine_matmul t01). Why: the item-side similarity step dominates I-ProtoMF's GPU time and memory (login-node A30, tuned ML-1M shape: 11.0 → 0.96 ms per step, 731 → 27 MB); added for the §2.3.3 regulariser experiment.

## feature_extraction/feature_extractor_factories.py (cosine_matmul switch, 2026-11-12)
- The generic `'prototypes'` builder reads the optional `cosine_matmul` key (default False) and passes it to `PrototypeEmbedding`. Why: see feature_extractors.py entry.

## rec_sys/rec_sys.py (LightFM feature-composed item bias, 2026-11-26)
- `RecSys`: with `use_bias` on and a `FeatureEmbedding` as the item extractor (the `lightfm` rows), the item bias is a width-1 `FeatureEmbedding` over the same features (b_i = Σ_f b_f, plus the ID bias row when `use_id_feature`), zero-initialised, and the score has no global term (Kula 2015, Eq. 1). Every other model keeps the per-ID biases and the global term; `use_bias=0` builds no bias parameters, as before (dc_checks/s0 t16). Why: the bias-free LightFM rows deviate from the published model, and a per-ID item bias is untrained for cold items.

## confs/hyper_params.py (LightFM feature-composed item bias, 2026-11-26)
- Comment only: the lightfm rows stay `use_bias=0` by default; `--fix rec_sys_param.use_bias=1` selects the paper's bias.
