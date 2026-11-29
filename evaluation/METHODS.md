# Seed-0 locked evaluation

`evaluate_seed0.py` evaluates the four downloaded best checkpoints. It never
trains a model or changes a website deployment. Run it with Ultralytics 8.4.174.

## Order and selection policy

1. Verify all image/label hashes against the original 500-image split manifest
   and verify all four best-checkpoint hashes against training metadata.
2. Save `evaluation_plan.json` before any inference.
3. Evaluate only the 75 validation images for each model. Evaluate confidence
   thresholds 0.30, 0.35, ..., 0.95, with NMS IoU fixed at 0.7.
4. Choose the threshold maximizing pooled mask F1 at mask IoU >= 0.50. Exact
   ties are broken by lower image-level counting MAE, then higher confidence.
   Each architecture receives its own threshold through the same procedure.
5. Write all four selected thresholds and checkpoint hashes to
   `frozen_settings.json` before the first test image is processed.
6. Evaluate all four models on the 75 internal-test images without retuning.
   The test metadata records the hash of the frozen settings.

The matching rule is the default one-to-one greedy implementation of
Ultralytics 8.4.174 `BaseValidator.match_predictions`. It is not a Hungarian
assignment. Mask IoU uses the same native validation raster processing as
training: overlapping label masks, mask ratio 4, not manually inferred shapes.
This evaluates the supplied annotations, not independent biological truth.

## AP versus the counting operating point

A single inference pass per model/split uses confidence 0.001 for native AP.
Cached predictions are filtered by strict confidence > selected threshold
for counting and fixed-threshold mask precision/recall/F1. Matching is
recomputed after filtering at every threshold, so removed predictions cannot
retain ground-truth matches. In this single-class confidence-ordered NMS
workflow, filtering higher thresholds does not require rerunning inference.

Official AP precision/recall fields are not the frozen-threshold precision and
recall. Use `selected_summary.json` for the latter. Do not describe mAP as
counting accuracy or the fraction of correct stomata.

The native confusion-matrix plots also belong to native validation: in this
version they use bounding-box matching at IoU > 0.45 and confidence > 0.001.
They are not the frozen-threshold mask confusion counts. For mask TP/FP/FN at
the selected threshold and IoU >= 0.50, use `selected_summary.json` and
`per_image_selected.csv`. Object detection does not define a finite count of
background true negatives, so specificity/overall classification accuracy
should not be calculated from an assumed true-negative count.

The model inference limit is frozen at 1,000. A preliminary validation-only
pass at the training limit of 300 stopped on `MST (11).jpg` because it reached
the cap. No test inference took place in that preliminary experiment. Its
files remain in `locked_evaluation_v1`; the corrected evaluation uses
`locked_evaluation_v4`. A second validation-only attempt (`v2`) was stopped
before test inference to repair quarter-resolution overlay export padding;
its computed validation metrics were not changed or used to tune the policy.
A third validation-only attempt (`v3`) was stopped before the test lock to
replace full-resolution mask stacks with memory-efficient polygon outlines.
Completed validation results from v2/v3 are reused only after matching the
entire policy, manifest hash, checkpoint hashes and runtime. Source metadata
hashes and identities are retained in the reused evaluation metadata.
This limit change is based on validation only, applies
equally to all four models, and does not alter the trained checkpoints.
These new AP evaluations are not exact reproductions of the training logs'
300-candidate AP setting. The evaluator aborts if any image
reaches this limit, if an NMS timeout occurs, if loader annotation counts
change, or if not all 75 unique images are covered.

## Counting formulas

For each image, error = predicted count - annotated ground-truth count.

- MAE = mean(abs(error)).
- RMSE = sqrt(mean(error squared)).
- Bias = mean(error), positive for overcounting.
- R2 agreement = 1 - sum(error squared) / sum((GT - mean(GT)) squared).
  It may be negative and is undefined for constant GT; it is not correlation squared.
- Precision = TP / (TP + FP).
- Recall = TP / (TP + FN).
- F1 = 2 TP / (2 TP + FP + FN).

Zero denominators produce 0 for precision/recall/F1 and JSON null for R2.
TP/FP/FN are pooled across images, not averaged image F1 scores. Count
metrics are averaged across images. Species summaries use manifest species
metadata; there is still only one object class, stomata.

## Output locations

Inside the supplied `comparison_seed0_v1` directory:

```text
locked_evaluation_v4/
  evaluation_plan.json
  frozen_settings.json
  internal_test_comparison.csv
  completed.json
MODEL/seed0/inference/locked_evaluation_v4/
  val/ or test/
    evaluation.json
    evaluation.log
    prediction_cache/*.npz
    per_image_thresholds.csv
    threshold_summary.csv
    per_image_selected.csv
    per_species_selected.csv
    selected_summary.json
    annotated_images/*.png
    predicted_labels/*.txt
    native PR/F1 curves, confusion matrices and validation sample plots
```

Prediction label files include confidence and are not ground-truth annotations.
Cache boxes/masks are in network-input coordinates; cached `imgsz`,
`ori_shape`, and `ratio_pad` describe how to map them back to the source image.
Selected exported polygon outlines use that mapping, including quarter-scale
letterbox gains and padding. They avoid materializing large mask stacks at
original resolution. Only selected-threshold
predictions are rendered; full AP-candidate masks remain in the cache.

The aggregate CSV records both official AP metrics and fixed-threshold
counting/mask metrics. Speed fields are local inference observations, not a
controlled DGX or website latency benchmark.

## Windows command

```powershell
& 'C:\path\to\stomaspot_runs\.eval-venv\Scripts\python.exe' -u `
  'C:\path\to\dataset\output\dgx_seed0\evaluate_seed0.py' `
  --dataset 'C:\path\to\dataset\Data_70_15_15' `
  --work 'C:\path\to\stomaspot_runs\comparison_seed0_v1' `
  --device cpu --threads 4
```

The isolated local environment uses the installed CPU PyTorch runtime, not
the DGX CUDA build. All four models use the same local evaluation runtime;
versions are saved in the plan. Existing global website packages are not
upgraded by the isolated Ultralytics installation.

Completed split evaluations may be reused only if the full identity matches.
The initial local command also supplies `--reuse-validation locked_evaluation_v2`
and `--reuse-validation locked_evaluation_v3` for the pretest cache repairs
described above. Test results are never reused from these preliminary runs.
An incomplete or mismatched output causes an error rather than silently
overwriting it. Do not rename a completed test experiment and repeatedly
retune against its outcomes.

### Export-only resume used for this experiment

After the first test pass completed, the image exporter was repaired to avoid
repeatedly decompressing the same cached mask array for each polygon. No
inference, matching, threshold selection or metric calculation changed.
The original frozen `evaluate_seed0.py` snapshot is retained unchanged.
`resume_evaluation.py` verifies its hash against the lock and checks that the
repaired source has an identical syntax tree outside `export_selected` before
substituting that renderer. The completed first test pass is reused, not rerun.
`export_repair.json` records both source hashes. Partial image exports can be
finished, but completed selected summaries are not overwritten.

For this already-frozen experiment, use the verified resume wrapper rather
than the revised evaluator directly:

```powershell
& 'C:\path\to\stomaspot_runs\.eval-venv\Scripts\python.exe' -u `
  'C:\path\to\dataset\output\dgx_seed0\resume_evaluation.py' `
  --dataset 'C:\path\to\dataset\Data_70_15_15' `
  --work 'C:\path\to\stomaspot_runs\comparison_seed0_v1'
```

After completion, `report_evaluation.py` independently checks output counts,
matching/count identities, checkpoint hashes and the pretest lock, and writes
`RESULTS.md` and `output_audit.json` in the experiment folder.

## Limitations

Seed 0 only; no run-to-run SD. The split is image-level, with biological
replicate independence unverified. Annotation correctness and out-of-bound
polygon conventions remain dataset limitations. Hibiscus is not evaluated by
this script. No deployment winner is chosen from internal-test outcomes.

## Implementation references

- https://github.com/ultralytics/ultralytics/blob/v8.4.174/ultralytics/models/yolo/segment/val.py
- https://github.com/ultralytics/ultralytics/blob/v8.4.174/ultralytics/engine/validator.py
- https://docs.ultralytics.com/modes/val/
