# STOMASPOT Dataset Split

500 paired images and class-0 stomata polygon labels. Source Data was copied, not moved or edited.

| Species | Filename prefixes | Train | Validation | Test |
| --- | --- | ---: | ---: | ---: |
| Jamun | JT1-, R-JT, R-JV | 42 | 9 | 9 |
| Ceriops | MST, MST(large) | 38 | 8 | 8 |
| Bruguiera | BGMST | 36 | 7 | 8 |
| Maize | MaizeST | 123 | 27 | 26 |
| Wheat | Wheat_ST | 111 | 24 | 24 |
| Total | | 350 | 75 | 75 |

## Reproducibility

Split seed: 42. The manifest records every assignment, original path and SHA-256 hash. Keep this identical split for all four model architectures and all training seeds. Species are stratification metadata, not five model classes. All labels remain class 0.

Use data.yaml for training. In this repository it has no absolute `path` entry, so its SHA-256 differs from the one recorded when the models were trained. The `source_image` and `source_label` columns in the manifest refer to the earlier `Data` layout. The split script itself performs no training.

## Scientific Limitations

Species mapping matches filename families and manuscript totals; representative images were visually inspected, but photos alone do not authenticate species identity. This is an image-level split, not a verified plant-, leaf-, slide- or field-independent split. Exact byte duplicates were checked; near-duplicate and overlapping fields were not comprehensively resolved. Related fields may cross splits. Recover biological provenance and revise assignments before claiming biological independence. If confirmed related views are found, keep them together, even if exact split counts must change.

All 500 images participated in the earlier dataset; the new test split is not unseen to old checkpoints. Train fresh from pretrained base checkpoints, select settings on validation only, lock the models, then evaluate on test. Keep Hibiscus outside these folders; any previously inspected/tuned-on Hibiscus set must not be described as untouched.

Existing out-of-range polygon coordinates were preserved, not clipped. See verification.json for affected rows. Dataset copying is verified, but annotation quality and the chosen Ultralytics loader still need checking before training.
