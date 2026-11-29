# STOMASPOT: frozen-threshold internal-test results

Completed local seed-0 evaluation. All four checkpoints were evaluated on the same 75-image internal holdout.

## Test counting and operating-point segmentation metrics

Mask matching: native Ultralytics 8.4.174 greedy one-to-one matching at mask IoU >= 0.50.
Confidence was selected from validation only, then frozen before test inference.

| Model | Confidence | Mask precision | Mask recall | Mask F1 | Count MAE | Count RMSE | Count bias |
|---|---:|---:|---:|---:|---:|---:|---:|
| yolov8n-seg | 0.45 | 0.9352 | 0.9733 | 0.9539 | 3.347 | 4.908 | +2.467 |
| yolov8s-seg | 0.45 | 0.9377 | 0.9643 | 0.9508 | 3.133 | 4.652 | +1.720 |
| yolo11n-seg | 0.45 | 0.9272 | 0.9650 | 0.9457 | 4.093 | 5.818 | +2.467 |
| yolo11s-seg | 0.40 | 0.9162 | 0.9804 | 0.9472 | 4.533 | 6.257 | +4.240 |

MAE, RMSE and bias are stomata per image; positive bias means overcounting.
These are agreement with the supplied annotation counts, not a claim that every true stoma was annotated correctly.

## Native AP metrics

AP uses the full confidence-ranked candidate list at confidence > 0.001; it is distinct from the frozen counting operating point.

| Model | Box mAP50 | Box mAP50-95 | Mask mAP50 | Mask mAP50-95 |
|---|---:|---:|---:|---:|
| yolov8n-seg | 0.9664 | 0.7052 | 0.9703 | 0.6863 |
| yolov8s-seg | 0.9664 | 0.7105 | 0.9696 | 0.6844 |
| yolo11n-seg | 0.9606 | 0.6946 | 0.9648 | 0.6688 |
| yolo11s-seg | 0.9659 | 0.7034 | 0.9698 | 0.6818 |

## Species-level counting

| Model | Species | Images | Count MAE | Count RMSE | Bias | Mask F1 |
|---|---|---:|---:|---:|---:|---:|
| yolov8n-seg | Bruguiera | 8 | 5.375 | 7.115 | +5.125 | 0.9547 |
| yolov8n-seg | Ceriops | 8 | 7.625 | 9.145 | +7.375 | 0.9526 |
| yolov8n-seg | Jamun | 9 | 2.889 | 3.859 | +0.222 | 0.9218 |
| yolov8n-seg | Maize | 26 | 1.654 | 2.103 | +0.269 | 0.9559 |
| yolov8n-seg | Wheat | 24 | 3.250 | 4.491 | +3.167 | 0.9649 |
| yolov8s-seg | Bruguiera | 8 | 5.250 | 7.399 | +5.250 | 0.9538 |
| yolov8s-seg | Ceriops | 8 | 5.375 | 7.133 | +5.375 | 0.9611 |
| yolov8s-seg | Jamun | 9 | 2.444 | 2.981 | -0.889 | 0.9312 |
| yolov8s-seg | Maize | 26 | 1.808 | 2.519 | +0.038 | 0.9576 |
| yolov8s-seg | Wheat | 24 | 3.375 | 4.713 | +2.125 | 0.9476 |
| yolo11n-seg | Bruguiera | 8 | 4.875 | 6.828 | +4.875 | 0.9581 |
| yolo11n-seg | Ceriops | 8 | 6.750 | 8.307 | +6.750 | 0.9531 |
| yolo11n-seg | Jamun | 9 | 3.889 | 4.655 | -1.667 | 0.9435 |
| yolo11n-seg | Maize | 26 | 1.846 | 2.602 | +0.923 | 0.9454 |
| yolo11n-seg | Wheat | 24 | 5.458 | 7.197 | +3.458 | 0.9389 |
| yolo11s-seg | Bruguiera | 8 | 5.500 | 7.649 | +5.500 | 0.9557 |
| yolo11s-seg | Ceriops | 8 | 8.750 | 10.989 | +8.750 | 0.9511 |
| yolo11s-seg | Jamun | 9 | 4.222 | 5.598 | +3.556 | 0.9140 |
| yolo11s-seg | Maize | 26 | 2.308 | 2.948 | +1.846 | 0.9534 |
| yolo11s-seg | Wheat | 24 | 5.333 | 6.436 | +5.167 | 0.9508 |

## Integrity and limitations

- All four best-checkpoint hashes still match training metadata and the frozen plan.
- All 500 source image/label pairs were hash-verified again after evaluation; the source data remain unchanged.
- All eight model/split outputs contain 75 image rows, 75 caches, 75 annotated images and 75 prediction-label files.
- TP/FP/FN identities, per-image counts, aggregate count formulas and confidence values passed an independent output audit.
- Confidence filtering and mask matching were recomputed from saved caches for all 600 model/image outputs. All four frozen thresholds match the declared validation-only selection policy.
- The frozen-settings hash matches every test run, and its timestamp precedes every test run.
- No NMS timeout was found in the final evaluations.
- Evaluation was local CPU PyTorch 2.9.1, not the DGX PyTorch 2.6/CUDA runtime; Ultralytics remained pinned to 8.4.174.
- The final evaluation limit is 1,000 candidates, raised from 300 after validation-only cap detection, before test inference. New AP scores are not exact reproductions of training-log AP at max_det=300.
- Pretest exporter repairs and reused matching validation caches are documented in METHODS.md and per-model evaluation metadata. The preliminary v1/v2/v3 folders are retained, not final report outputs.
- An export-only repair after the first completed test pass avoided repeated mask decompression. An AST check confirmed all code outside the renderer was unchanged; the completed test pass was reused, not rerun. Original and repaired source hashes are in export_repair.json.
- Seed 0 only: no run-to-run standard deviation or statistically established architecture winner.
- Image-level holdout only: plant/leaf/slide independence and near-duplicate leakage remain unverified.
- Annotation quality and out-of-bound polygon conventions remain limitations; labels were not silently corrected.
- Hibiscus external evaluation remains pending. These outputs do not establish external-species robustness.
- No website settings, deployed checkpoint or training result was changed.

## Files

The aggregate table is `internal_test_comparison.csv`. The threshold lock is `frozen_settings.json`.
Per-model outputs are in `MODEL/seed0/inference/locked_evaluation_v4/{val,test}` beside the training folders.
Use `per_image_selected.csv` for count/error details, `per_species_selected.csv` for species summaries, and `evaluation.json` for native AP metrics and provenance.
Prediction TXT files contain confidence and are not ground-truth labels. Annotated images show predicted outlines, not TP/FP/FN classification.
Native confusion-matrix plots use box IoU > 0.45 and confidence > 0.001. They are not frozen-threshold mask confusion counts; use selected_summary.json for the latter. Background true negatives are not defined.
