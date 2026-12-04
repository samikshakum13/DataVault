"""
Convert the real DataTurks "Entity Recognition in Resumes" dataset
(200 real resumes scraped from Indeed, manually annotated) into our
label schema and spaCy training format.

This is REAL, noisy resume text -- unlike our synthetic generator, it
contains descriptive prose, bullet points, inconsistent formatting, and
all the messiness actual resumes have. Combining this with the synthetic
data teaches the model what to IGNORE, not just what to tag.

Label mapping (DataTurks -> our schema):
  Name                 -> PERSON
  Designation          -> JOB_TITLE
  Companies worked at  -> ORG
  Skills               -> SKILL
  Location             -> GPE
  Email Address        -> EMAIL
  Graduation Year      -> DATE
  College Name         -> (dropped - not in our extraction schema)
  Degree               -> (dropped)
  Years of Experience  -> (dropped - numeric summary, not a span we use)
  UNKNOWN              -> (dropped)
"""
import json
from pathlib import Path

import spacy
from spacy.tokens import DocBin

LABEL_MAP = {
    "Name": "PERSON",
    "Designation": "JOB_TITLE",
    "Companies worked at": "ORG",
    "Skills": "SKILL",
    "Location": "GPE",
    "Email Address": "EMAIL",
    "Graduation Year": "DATE",
}

DATASET_DIR = Path(__file__).parent / "datasets"


def load_dataturks(path):
    examples = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            text = d["content"]
            entities = []
            for ann in d.get("annotation", []):
                labels = ann.get("label", [])
                if not labels or labels[0] not in LABEL_MAP:
                    continue
                mapped_label = LABEL_MAP[labels[0]]
                for point in ann.get("points", []):
                    start, end = point["start"], point["end"] + 1  # DataTurks end is inclusive
                    # Skip the giant multi-line "Skills" blocks that are really
                    # whole paragraphs, not a single entity span -- too noisy to train on
                    if mapped_label == "SKILL" and (end - start) > 60:
                        continue
                    entities.append((start, end, mapped_label))
            examples.append({"text": text, "entities": entities})
    return examples


def to_docbin(examples, nlp):
    db = DocBin()
    skipped_resumes = 0
    skipped_spans = 0
    total_spans = 0
    STRIP_CHARS = " \t\r\n,.;:-|\u2022"
    for ex in examples:
        doc = nlp.make_doc(ex["text"])
        text = ex["text"]
        ents = []
        for start, end, label in ex["entities"]:
            total_spans += 1
            # trim whitespace/punctuation at span edges (spaCy NER requires clean edges)
            while start < end and text[start] in STRIP_CHARS:
                start += 1
            while end > start and text[end - 1] in STRIP_CHARS:
                end -= 1
            if end <= start:
                skipped_spans += 1
                continue
            span = doc.char_span(start, end, label=label, alignment_mode="contract")
            if span is None or len(span) == 0 or span[0].is_space or span[-1].is_space or span[0].is_punct or span[-1].is_punct:
                skipped_spans += 1
                continue
            ents.append(span)
        try:
            doc.ents = ents
        except ValueError:
            ents = sorted(ents, key=lambda s: s.end - s.start, reverse=True)
            filtered, occupied = [], set()
            for s in ents:
                rng = set(range(s.start, s.end))
                if rng & occupied:
                    continue
                occupied |= rng
                filtered.append(s)
            doc.ents = filtered
        if len(doc.ents) == 0:
            skipped_resumes += 1
            continue
        db.add(doc)
    return db, skipped_resumes, skipped_spans, total_spans


def main():
    nlp = spacy.blank("en")

    print("Converting real training data (DataTurks, 200 resumes)...")
    train_examples = load_dataturks(DATASET_DIR / "real_traindata.json")
    train_db, skip_r, skip_s, total_s = to_docbin(train_examples, nlp)
    train_db.to_disk(DATASET_DIR / "real_train.spacy")
    print(f"  {len(train_examples)} resumes -> {len(train_examples) - skip_r} usable")
    print(f"  Spans: {total_s} total, {skip_s} failed char alignment ({skip_s/max(total_s,1)*100:.1f}%)")

    print("\nConverting real test data (DataTurks, 20 held-out resumes)...")
    test_examples = load_dataturks(DATASET_DIR / "real_testdata.json")
    test_db, skip_r2, skip_s2, total_s2 = to_docbin(test_examples, nlp)
    test_db.to_disk(DATASET_DIR / "real_test.spacy")
    print(f"  {len(test_examples)} resumes -> {len(test_examples) - skip_r2} usable")
    print(f"  Spans: {total_s2} total, {skip_s2} failed char alignment ({skip_s2/max(total_s2,1)*100:.1f}%)")


if __name__ == "__main__":
    main()
