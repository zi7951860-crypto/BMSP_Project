# splits/

`python -m bmsp splits` regenerates `splits.json` from the fixed lists in
`src/bmsp/splits.py` and seed 42.

- `records`: the 44 non-paced MIT-BIH records (excluded paced records: 102, 104, 107, 217).
- `original_de_chazal`: the de Chazal et al. (2004) DS1/DS2 partition (22 / 22).
- `primary`: patient-disjoint primary split. DS1 = original DS1 + 202 (23 records);
  DS2 = original DS2 - 202 (21 records). Records 201 and 202 are from the same
  subject, so both are in DS1.
- `cv_folds`: five record-grouped validation folds inside primary DS1 (seed 42);
  each fold lists its `validation` records and the matching `training` = DS1 − validation.

The record lists are transcribed from de Chazal, O'Dwyer & Reilly (2004) as recorded
in `research/mit-bih-inter-patient-protocol.md` (branch
`research/mit-bih-inter-patient-protocol`).
