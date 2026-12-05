"""
Keep only the labels the model is responsible for in the hybrid system.
EMAIL, PHONE, SKILL are handled by regex/keyword matching (more reliable),
so they are removed from the training and test data for the model.
"""
import spacy
from pathlib import Path
from spacy.tokens import DocBin

KEEP = {"PERSON", "ORG", "JOB_TITLE", "GPE", "DATE"}
D = Path(__file__).parent / "datasets"
nlp = spacy.blank("en")


def filtered(paths):
    db = DocBin()
    n = 0
    for p in paths:
        for doc in DocBin().from_disk(D / p).get_docs(nlp.vocab):
            doc.ents = [e for e in doc.ents if e.label_ in KEEP]
            if doc.ents:
                db.add(doc)
                n += 1
    return db, n


for out, srcs in {
    "train_v3.spacy": ["train.spacy", "real_train.spacy"],
    "dev_v3.spacy": ["dev.spacy"],
    "real_test_v3.spacy": ["real_test.spacy"],
    "heldout_test_v3.spacy": ["heldout_test.spacy"],
}.items():
    db, n = filtered(srcs)
    db.to_disk(D / out)
    print(f"{out}: {n} docs")
