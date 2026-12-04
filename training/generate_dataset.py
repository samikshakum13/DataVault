"""
Generate the synthetic labeled dataset for NER training.

Produces:
- train.spacy      : examples from templates A-F (seen formats), for training
- dev.spacy        : held-out examples from templates A-F (same formats, new
                      random instances), for standard validation during training
- heldout_test.spacy : examples from templates G-H (formats NEVER used in
                      training), to honestly measure generalization

Also writes human-readable .jsonl versions of each for inspection.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from data_gen.templates import TRAIN_TEMPLATES, HELDOUT_TEST_TEMPLATES

import spacy
from spacy.tokens import DocBin

random.seed(42)

OUT_DIR = Path(__file__).parent / "datasets"
OUT_DIR.mkdir(exist_ok=True)

N_PER_TRAIN_TEMPLATE = 40   # 6 templates x 40 = 240 examples
N_DEV_PER_TEMPLATE = 8      # 6 templates x 8 = 48 examples
N_PER_HELDOUT_TEMPLATE = 25 # 2 templates x 25 = 50 held-out test examples


def generate_examples(templates, n_per_template):
    examples = []
    for template_fn in templates:
        for _ in range(n_per_template):
            text, entities = template_fn()
            examples.append({"text": text, "entities": entities, "template": template_fn.__name__})
    random.shuffle(examples)
    return examples


def to_docbin(examples, nlp):
    db = DocBin()
    skipped = 0
    for ex in examples:
        doc = nlp.make_doc(ex["text"])
        ents = []
        for start, end, label in ex["entities"]:
            span = doc.char_span(start, end, label=label, alignment_mode="contract")
            if span is not None:
                ents.append(span)
        try:
            doc.ents = ents
        except ValueError:
            # overlapping spans - keep the longest, drop overlaps
            ents = sorted(ents, key=lambda s: s.end - s.start, reverse=True)
            filtered = []
            occupied = set()
            for s in ents:
                token_range = set(range(s.start, s.end))
                if token_range & occupied:
                    continue
                occupied |= token_range
                filtered.append(s)
            doc.ents = filtered
        if len(doc.ents) == 0:
            skipped += 1
            continue
        db.add(doc)
    return db, skipped


def save_jsonl(examples, path):
    with open(path, "w") as f:
        for ex in examples:
            f.write(json.dumps(ex) + "\n")


def main():
    print("Generating synthetic resume dataset...")
    nlp = spacy.blank("en")

    train_examples = generate_examples(TRAIN_TEMPLATES, N_PER_TRAIN_TEMPLATE)
    dev_examples = generate_examples(TRAIN_TEMPLATES, N_DEV_PER_TEMPLATE)
    heldout_examples = generate_examples(HELDOUT_TEST_TEMPLATES, N_PER_HELDOUT_TEMPLATE)

    print(f"  Train examples (formats A-F): {len(train_examples)}")
    print(f"  Dev examples (formats A-F, unseen instances): {len(dev_examples)}")
    print(f"  Held-out test examples (formats G-H, NEVER trained on): {len(heldout_examples)}")

    train_db, train_skip = to_docbin(train_examples, nlp)
    dev_db, dev_skip = to_docbin(dev_examples, nlp)
    heldout_db, heldout_skip = to_docbin(heldout_examples, nlp)

    train_db.to_disk(OUT_DIR / "train.spacy")
    dev_db.to_disk(OUT_DIR / "dev.spacy")
    heldout_db.to_disk(OUT_DIR / "heldout_test.spacy")

    save_jsonl(train_examples, OUT_DIR / "train.jsonl")
    save_jsonl(dev_examples, OUT_DIR / "dev.jsonl")
    save_jsonl(heldout_examples, OUT_DIR / "heldout_test.jsonl")

    print(f"\nSkipped (no valid entity spans after alignment): train={train_skip}, dev={dev_skip}, heldout={heldout_skip}")
    print(f"\nSaved to {OUT_DIR}/")
    print("  train.spacy, dev.spacy, heldout_test.spacy (for spaCy training)")
    print("  train.jsonl, dev.jsonl, heldout_test.jsonl (human-readable)")


if __name__ == "__main__":
    main()
