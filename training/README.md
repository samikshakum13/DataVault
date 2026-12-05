# NER Training Pipeline

How the model in `models/resume_ner` was built and how to reproduce it.

## What gets trained
A spaCy NER model (CNN, not a transformer). The text encoder (`tok2vec`) is sourced from the pretrained `en_core_web_sm`; a new NER head is trained on top. Labels: `PERSON`, `ORG`, `JOB_TITLE`, `GPE`, `DATE`.

EMAIL, PHONE and SKILL are **not** model labels. Regex/keyword matching handles them better, and the real training data's skill labels were too inconsistent to learn from (skills F1 was ~9 when tried).

## Data
| Source | Size | Used for |
|--------|------|----------|
| Synthetic resumes (`data_gen/`), 6 layouts (A-F) | 240 train / 48 dev | Layout variety, exact auto-generated labels |
| Real resumes, [DataTurks](https://github.com/DataTurks-Engg/Entity-Recognition-In-Resumes-SpaCy) train split | 199 | Teaches the model to ignore descriptive prose and bullets |
| Real resumes, DataTurks test split | 20 | **Evaluation** (never trained on) |
| Synthetic resumes, 2 unseen layouts (G-H) | 50 | Layout-generalization test |

The DataTurks files are third-party data and are not committed. Download them (step 2).

## Reproduce
```bash
pip install spacy pdfplumber
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl

# 1. synthetic data
python training/generate_dataset.py

# 2. real data
git clone https://github.com/DataTurks-Engg/Entity-Recognition-In-Resumes-SpaCy.git /tmp/dataturks
cp /tmp/dataturks/traindata.json training/datasets/real_traindata.json
cp /tmp/dataturks/testdata.json  training/datasets/real_testdata.json
python training/convert_real_data.py

# 3. keep the 5 model labels, build train/dev/test sets
python training/filter_labels.py

# 4. train
python -m spacy train training/config.cfg --output training/model_output \
  --paths.train training/datasets/train_v3.spacy --paths.dev training/datasets/dev_v3.spacy \
  --training.max_epochs 30

# 5. evaluate on unseen data
python -m spacy evaluate training/model_output/model-best training/datasets/real_test_v3.spacy
python -m spacy evaluate training/model_output/model-best training/datasets/heldout_test_v3.spacy

# 6. ship it
cp -r training/model_output/model-best models/resume_ner
```

## Results (v3, the shipped model)
| Test set | P | R | F1 |
|----------|---|---|----|
| 20 real unseen resumes | 66.2 | 49.8 | **56.8** |
| 50 synthetic resumes, unseen layouts | 100.0 | 96.1 | 98.0 |

Real-resume per label (F1): PERSON 92.3, ORG 66.1, JOB_TITLE 57.8, GPE 45.1. DATE is 0 on real data only because that dataset labels graduation years, not job date ranges. Dates are covered by the rule-based extractor.

## History (what was tried)
1. **v1, synthetic data only:** 96.5 F1 on held-out synthetic layouts, but on a real resume it tagged random fragments of bullet-point sentences (the synthetic data had no prose to ignore). The synthetic score did not reflect real-world performance.
2. **v2, synthetic + real, 8 labels:** garbage tagging fixed; real-resume F1 55. SKILL was ~9 F1, and EMAIL/PHONE were mis-tagged on years and URLs.
3. **v3, synthetic + real, 5 labels (shipped):** drops the noisy labels, rules own them. Real-resume F1 56.8 vs 54.0 for v2 on the same labels.

## Known weaknesses
- Real-resume F1 is ~57. This is a small CNN trained on ~440 documents.
- GPE and JOB_TITLE are the weakest labels; the DataTurks annotations for them are inconsistent.
- Synthetic company, title and skill vocabulary is limited, so the synthetic-only score overstates quality.
