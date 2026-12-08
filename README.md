# DataVault

Resume information extraction using a custom-trained spaCy NER model combined with rule-based extraction.

Upload a resume PDF and get structured JSON back: name, email, phone, companies, locations, skills and work history.

**Live demo:** https://datavault-jn6d.onrender.com (hosted on Render's free plan, so the first visit after a quiet period takes about a minute to wake up)

## Overview

Resumes have no fixed layout, so no single technique works for every field. DataVault uses a hybrid approach:

- **Trained NER model** (spaCy) for fields that depend on context: names, companies, job titles, locations, dates.
- **Rules** (regex and keyword lists) for fields with a fixed shape: emails, phone numbers, skills.
- **Post-filters** that reject invalid output, such as a skill name returned as a company or a section heading returned as a job title.

The model was trained on a mix of real resumes ([DataTurks dataset](https://github.com/DataTurks-Engg/Entity-Recognition-In-Resumes-SpaCy)) and generated resumes in several layouts. The full pipeline is in [`training/`](training/README.md).

## Results

Evaluated on data the model never saw during training.

| Test set | Precision | Recall | F1 |
|----------|-----------|--------|----|
| 20 real resumes (DataTurks test split) | 66.2 | 49.8 | **56.8** |
| 50 generated resumes in 2 unseen layouts | 100.0 | 96.1 | 98.0 |

F1 combines precision (how many extracted items were correct) and recall (how many real items were found) into one score out of 100.

Per-label F1 on the real resumes: PERSON 92.3, ORG 66.1, JOB_TITLE 57.8, GPE 45.1.

The real-resume score is the one that reflects actual use. The generated-resume score only shows that the model handles new layouts; the generated data uses a limited vocabulary, so it overstates accuracy.

The completeness score shown in the interface reports how many key fields (name, email, companies, skills) were found. It is not an accuracy measure.

## Architecture

```
Resume PDF
    |
    |-- pdfplumber: text extraction
    |
    |-- Rule-based extraction: emails, phones, skills, years, work-history lines
    |
    |-- Trained spaCy NER (models/resume_ner): PERSON, ORG, JOB_TITLE, GPE, DATE
    |        |
    |        '-- Post-filters: reject malformed or misclassified entities
    |
    '-- Merge and de-duplicate --> structured JSON
```

If `models/resume_ner` is missing, extraction falls back to rules only. The same extraction code serves the Flask web app, the FastAPI service and the legacy Gradio interface.

## Quick Start

```bash
git clone https://github.com/samikshakum13/DataVault.git
cd DataVault
python -m venv venv
venv\Scripts\activate        # Windows; use `source venv/bin/activate` on Linux/macOS
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**Web app**

```bash
python app_flask.py            # http://localhost:5000
```

**REST API**

```bash
python src/api.py              # http://localhost:8000/docs
```

**Tests** (needs the development dependencies)

```bash
pip install -r requirements-dev.txt
pytest tests/ -v               # 22 tests
```

**Docker**

```bash
docker build -t datavault .
docker run -p 8080:8080 datavault    # http://localhost:8080
```

The image runs the Flask app under Gunicorn and reads the port from the `PORT` environment variable, which hosting platforms such as Render and Google Cloud Run set.

## API Usage

```bash
curl -X POST http://localhost:8000/extract -F "file=@resume.pdf"
```

Example response (sample resume):

```json
{
  "success": true,
  "filename": "resume.pdf",
  "pages": 1,
  "quality_score": 1.0,
  "entities": {
    "names": ["Priya Singh"],
    "emails": ["priya.singh@gmail.com"],
    "phones": ["+91 98765 12345"],
    "companies": ["TechCorp Solutions", "Infosys Technologies"],
    "locations": ["Mumbai, Maharashtra"],
    "skills": ["Python", "SQL", "Machine Learning", "TensorFlow"],
    "experience": [
      "Senior Data Scientist at TechCorp Solutions (January 2022 - Present)",
      "Data Scientist at Infosys Technologies (June 2021 - December 2021)"
    ]
  }
}
```

`POST /extract-batch` accepts multiple files and `GET /health` is a health check. See [docs/API.md](docs/API.md).

## Project Structure

```
DataVault/
|-- app_flask.py            Flask server (web UI and /api/extract)
|-- frontend.html           Web interface
|-- models/resume_ner/      Trained spaCy NER model
|-- Dockerfile              Container image for deployment
|-- src/
|   |-- extract.py          PDF text extraction
|   |-- clean.py            Text cleaning
|   |-- ner.py              Hybrid entity extraction (model + rules + filters)
|   |-- pipeline.py         Batch processing with fuzzy de-duplication
|   |-- api.py              FastAPI service
|   |-- app.py              Gradio interface (original UI)
|   |-- process_resume.py   Single-resume helper
|   |-- data_organizer.py   Train/test split of sample resumes
|   '-- resume_parser.py    Earlier pyresparser-based parser (not used)
|-- training/               Data generation, conversion and training config
|-- tests/                  Unit and integration tests
|-- data/                   Sample resumes and outputs
|-- docs/                   API, architecture, install and usage guides
|-- requirements.txt        Runtime dependencies
'-- requirements-dev.txt    Test and development dependencies
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| PDF extraction | pdfplumber |
| NER | spaCy (custom-trained model, sourced from en_core_web_sm) |
| Web app | Flask, Gunicorn, HTML/CSS/JavaScript |
| API | FastAPI, Uvicorn |
| Testing | pytest |
| Packaging | Docker |

## Limitations

- Real-resume F1 is 56.8. The model is a small CNN trained on about 440 documents, and more labeled data is the most direct way to improve it.
- JOB_TITLE and GPE are the weakest labels because the annotations for them in the public dataset are inconsistent.
- The skills list is hand-written, so skills outside it are not detected.
- Work-history extraction expects entries in the form `Title | Company, City | Dates`; other layouts rely on the model alone.
- Scanned (image-only) PDFs are not supported; there is no OCR step.

## Roadmap

- Deploy the same Docker image to a major cloud provider such as Google Cloud Run or AWS
- Add continuous integration to run the test suite on every push
- Expand the labeled training data to improve job title and location accuracy

## Development Milestones

| Phase | Scope | Status |
|-------|-------|--------|
| 1 | Resume data preparation and PDF text extraction | Complete |
| 2 | Text cleaning and rule-based entity extraction | Complete |
| 3 | Processing pipeline, Gradio interface and FastAPI service | Complete |
| 4 | Test suite (22 tests) and documentation | Complete |
| 5 | Flask web app with custom frontend | Complete |
| 6 | Custom NER model training and hybrid extraction | Complete |
| 7 | Docker packaging and deployment on Render | Complete |

## Author

**Samiksha Kumbhalkar**
B.Tech, Electronics and Telecommunication Engineering, MKSSS Cummins College of Engineering for Women, Nagpur

[LinkedIn](https://linkedin.com/in/samiksha-kumbhalkar-a71279256) | [GitHub](https://github.com/samikshakum13)

## License

MIT. See [LICENSE](LICENSE).
