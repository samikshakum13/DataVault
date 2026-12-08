"""
Resume NER - Hybrid approach (Regex + spaCy)
Better accuracy for names, emails, phones, companies
"""

import spacy
import re
from pathlib import Path

class ResumeNER:
    """Named Entity Recognition for resumes - Hybrid approach."""

    def __init__(self):
        """Initialize spaCy model."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            print("Downloading spaCy model...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")

        # Trained resume NER model (PERSON, ORG, JOB_TITLE, GPE, DATE).
        # If missing, the system falls back to pure rule-based extraction.
        self.model = None
        model_dir = Path(__file__).resolve().parent.parent / "models" / "resume_ner"
        if model_dir.exists():
            try:
                self.model = spacy.load(model_dir)
            except Exception as e:
                print(f"Could not load trained NER model ({e}); using rules only.")

    # ==================== NAMES ====================
    def extract_names_regex(self, text):
        """Extract names from first 5 lines (where resumes put names)."""
        names = []
        lines = text.split('\n')[:5]

        for line in lines:
            line = line.strip()
            if not line or len(line) > 80:  # Skip long lines (those aren't names)
                continue

            # Pattern: 2-3 capitalized words (typical name format)
            # Example: "Rahul Verma" or "John Smith Jr"
            pattern = r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})$'
            match = re.match(pattern, line)

            if match:
                name = match.group(1)
                # Skip common resume keywords
                skip_words = ['resume', 'cv', 'profile', 'data', 'analyst', 'engineer']
                if not any(skip in name.lower() for skip in skip_words):
                    names.append(name)
                    break  # Take first match

        return names

    # ==================== EMAILS ====================
    def extract_emails(self, text):
        """Extract emails using regex (99% accurate)."""
        pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        return re.findall(pattern, text)

    # ==================== PHONES ====================
    def extract_phones(self, text):
        """Extract phone numbers from resume."""

        patterns = [
            # India: +91 98765 43210
            r'\+91[\s-]*[6-9]\d{4}[\s-]*\d{5}',

            # India: +91 9876543210
            r'\+91[\s-]*[6-9]\d{9}',

            # India: 98765 43210
            r'\b[6-9]\d{4}[\s-]\d{5}\b',

            # India: 9876543210
            r'\b[6-9]\d{9}\b',

            # India with 0: 09876543210
            r'\b0[6-9]\d{9}\b',

            # US: +1 9876543210
            r'\+1[\s-]*\d{10}',

            # General international format
            r'\+\d{1,3}[\s-]*\d{7,12}',

            # US/North America with separators: +1-555-123-4567, 555-123-4567, (555) 987-6543
            r'\+\d{1,3}[-.\s]\d{3}[-.\s]\d{3}[-.\s]\d{4}',
            r'\(\d{3}\)\s*\d{3}[-.\s]\d{4}',
            r'\b\d{3}[-.]\d{3}[-.]\d{4}\b'
        ]

        phones = []

        for pattern in patterns:
            matches = re.findall(pattern, text)
            phones.extend(matches)

        # Clean spaces and hyphens
        phones = [phone.strip() for phone in phones]

        return list(dict.fromkeys(phones))

    # ==================== COMPANIES ====================
    def extract_companies_regex(self, text):
        """Extract companies using experience context."""

        companies = []

        # Find EXPERIENCE section
        experience_match = re.search(
            r'(?:PROFESSIONAL\s+EXPERIENCE|EXPERIENCE|WORK EXPERIENCE)'
            r'(.*?)(?=\n(?:EDUCATION|SKILLS|PROJECTS|CERTIFICATIONS|LANGUAGES)\b|\Z)',
            text,
            re.IGNORECASE | re.DOTALL
        )

        if not experience_match:
            return companies

        experience_text = experience_match.group(1)

        # Pattern: Title | Company, Location | Dates
        # Extract JUST the company name (before comma)
        pattern = re.compile(
            r'\|\s*([A-Z][A-Za-z0-9&.\s]+?)(?:,|\s\|)',  # Company name between pipes
            re.IGNORECASE
        )

        matches = pattern.findall(experience_text)
        
        for company in matches:
            company = company.strip()
            # Remove location if attached
            if ',' in company:
                company = company.split(',')[0].strip()
            # Skip short/invalid names
            if len(company) > 2 and not any(x in company.lower() for x in ['to', 'at', 'in', 'of']):
                if company not in companies:
                    companies.append(company)
        
        return companies

        for company in matches:

            company = company.strip(" ,.-|:")

            if 1 <= len(company.split()) <= 5:

                if company not in companies:
                    companies.append(company)

        return companies

    # ==================== LOCATIONS ====================
    def extract_locations_spacy(self, text):
        """Extract locations from resume using strong location patterns."""

        locations = []

        # ---------------------------------------------------------
        # 1. Strong pattern: City, State / City, Country
        # ---------------------------------------------------------
        location_pattern = re.compile(
            r'\b'
            r'([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)'
            r',\s*'
            r'([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)'
            r'(?:,\s*([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*))?'
            r'\b'
        )

        for match in location_pattern.finditer(text):

            city = match.group(1).strip()
            state = match.group(2).strip()
            country = match.group(3)

            if country:
                location = f"{city}, {state}, {country.strip()}"
            else:
                location = f"{city}, {state}"

            locations.append(location)

        # ---------------------------------------------------------
        # 2. Location mentioned after a location-related label
        # ---------------------------------------------------------
        labelled_pattern = re.compile(
            r'(?:location|address|based in|located in|residing in)'
            r'\s*[:\-]?\s*'
            r'([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*'
            r'(?:,\s*[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)?)',
            re.IGNORECASE
        )

        for match in labelled_pattern.finditer(text):
            location = match.group(1).strip()
            locations.append(location)

        # ---------------------------------------------------------
        # 3. Remove duplicates
        # ---------------------------------------------------------
        locations = list(dict.fromkeys(locations))

        return locations

    # ==================== SKILLS ====================
    _SKILLS = [
        'python', 'java', 'c++', 'javascript', 'sql', 'r programming', 'r', 'scala', 'go', 'rust',
        'kotlin', 'vba', 'bash', 'shell', 'perl', 'ruby', 'pandas', 'numpy', 'matplotlib',
        'seaborn', 'scikit-learn', 'sklearn', 'tensorflow', 'keras', 'pytorch', 'xgboost',
        'catboost', 'lightgbm', 'spark', 'pyspark', 'hadoop', 'postgresql', 'postgres', 'mysql',
        'sqlite', 'mongodb', 'cassandra', 'snowflake', 'bigquery', 'redshift', 'oracle',
        'dynamodb', 'elasticsearch', 'redis', 'hbase', 'tableau', 'power bi', 'looker', 'qlikview',
        'google data studio', 'excel', 'grafana', 'metabase', 'aws', 'azure', 'gcp',
        'google cloud', 'docker', 'kubernetes', 'git', 'jenkins', 'terraform', 'airflow', 'dbt',
        'ci/cd', 'gitlab', 'github', 'bitbucket', 'machine learning', 'deep learning', 'nlp',
        'computer vision', 'data analysis', 'data science', 'data engineering', 'analytics', 'etl',
        'elt', 'predictive modeling', 'statistical analysis', 'api', 'rest', 'graphql', 'json',
        'xml', 'http', 'websocket', 'jira', 'confluence', 'slack', 'salesforce', 'sap', 'linux',
        'windows', 'unix', 'sql optimization', 'data pipeline', 'business intelligence',
        'data warehouse',
    ]

    # Words that are also ordinary English: only counted when written like a skill name
    _AMBIGUOUS_SKILLS = {"go", "rest", "shell", "rust", "ruby", "perl", "windows", "unix", "slack"}

    _SKILL_ACRONYMS = {"sql", "aws", "gcp", "api", "etl", "elt", "vba", "sap", "http", "xml", "json", "dbt", "rest"}

    _SKILL_CANON = {
        "power bi": "Power BI", "postgresql": "PostgreSQL", "postgres": "PostgreSQL", "mysql": "MySQL",
        "mongodb": "MongoDB", "tensorflow": "TensorFlow", "pytorch": "PyTorch", "bigquery": "BigQuery",
        "github": "GitHub", "gitlab": "GitLab", "scikit-learn": "Scikit-learn", "sklearn": "Scikit-learn",
        "javascript": "JavaScript", "pyspark": "PySpark", "numpy": "NumPy", "nlp": "NLP", "sqlite": "SQLite",
        "dynamodb": "DynamoDB", "xgboost": "XGBoost", "lightgbm": "LightGBM", "catboost": "CatBoost",
        "qlikview": "QlikView", "ci/cd": "CI/CD", "c++": "C++", "r": "R", "r programming": "R",
        "hbase": "HBase", "dbt": "dbt", "sql optimization": "SQL optimization", "google data studio": "Google Data Studio",
    }

    def _skill_display(self, skill):
        if skill in self._SKILL_CANON:
            return self._SKILL_CANON[skill]
        if skill in self._SKILL_ACRONYMS:
            return skill.upper()
        return skill.title()

    def extract_skills(self, text):
        """Find known skills; returns clean display names in order of first appearance."""
        found = {}
        for skill in self._SKILLS:
            if skill == "r":
                # a bare "R" only counts inside a list: "Python, R, SQL"
                m = re.search(r"(?:(?<=[,;|•]\s)|(?<=[,;|•]))R(?=\s*(?:[,;|•]|\n|$))", text)
            elif skill in self._AMBIGUOUS_SKILLS:
                pat = r"(?<![A-Za-z0-9])(?:" + skill.capitalize() + "|" + skill.upper() + r")(?![A-Za-z0-9])"
                m = re.search(pat, text)
            else:
                m = re.search(r"(?<![A-Za-z0-9])" + re.escape(skill) + r"(?![A-Za-z0-9])", text, re.IGNORECASE)
            if m:
                name = self._skill_display(skill)
                if name not in found or m.start() < found[name]:
                    found[name] = m.start()
        return sorted(found, key=found.get)

    # ==================== YEARS/DATES ====================
    def extract_years(self, text):
        """Extract years (education, experience)."""
        # Pattern: 4-digit years (1990-2099)
        pattern = r'\b(19\d{2}|20\d{2})\b'
        years = re.findall(pattern, text)
        return sorted(list(set(years)))

    # ==================== EXTRACT ALL ====================
    # ==================== EXPERIENCE ====================
    def extract_experience(self, text):
        """Extract work history lines of the form 'Title | Company, City | Dates'
        (pipes or bullets as separators) from the experience section."""
        section = re.search(
            r"(?i:PROFESSIONAL\s+EXPERIENCE|WORK\s+EXPERIENCE|EMPLOYMENT\s+HISTORY|EXPERIENCE)\s*\n"
            r"(.*?)(?=\n[A-Z][A-Z &]{3,}\n|\Z)",
            text, re.DOTALL,
        )
        if not section:
            return []

        experience = []
        for line in section.group(1).split("\n"):
            line = line.strip()
            if not line or line[0] in "-\u2022\uf0b7*" or len(line.split()) > 15:
                continue
            parts = [x.strip() for x in re.split(r"\s*[|\u2022]\s*", line)]
            if len(parts) < 3:
                continue
            title, company_loc, dates = parts[0], parts[1], parts[2]
            company = company_loc.split(",")[0].strip()
            if len(title) > 4 and len(company) > 2 and re.search(r"(19|20)\d{2}|present", dates, re.I):
                entry = f"{title} at {company} ({dates})"
                if entry not in experience:
                    experience.append(entry)
        return experience[:10]

    @staticmethod
    def _dedupe_phones(phones):
        """Same number written with/without country code counts once; keep the fuller form."""
        best = {}
        for ph in phones:
            digits = re.sub(r"\D", "", ph)
            key = digits[-10:] if len(digits) >= 10 else digits
            if key not in best or len(ph) > len(best[key]):
                best[key] = ph
        return list(best.values())

    @staticmethod
    def _format_phones(phones):
        """Indian numbers become '+91 XXXXX XXXXX'; other formats are left as written."""
        out = []
        for ph in phones:
            digits = re.sub(r"\D", "", ph)
            if len(digits) == 10 and digits[0] in "6789":
                ph = f"+91 {digits[:5]} {digits[5:]}"
            elif len(digits) == 12 and digits.startswith("91"):
                ph = f"+91 {digits[2:7]} {digits[7:]}"
            if ph not in out:
                out.append(ph)
        return out

    def _extract_all_rules(self, text):
        """Extract entities - WORKS ON ANY RESUME FORMAT."""

        # ===== NAMES =====
        names = []

        # Take first 10 non-empty lines
        lines = [line.strip() for line in text.splitlines() if line.strip()][:10]

        name_pattern = r"^[A-Z][A-Za-z.'-]*(?:\s+[A-Z][A-Za-z.'-]*){1,3}$"

        skip_words = {
            "resume",
            "curriculum",
            "vitae",
            "profile",
            "summary",
            "professional",
            "technical",
            "skills",
            "experience",
            "education",
            "projects",
            "certifications",
            "languages",
            "data",
            "analyst",
            "engineer",
            "developer",
            "power",
            "bi",
        }

        for line in lines:

            # Ignore contact/location lines
            if "@" in line or re.search(r"\+?\d[\d\s().-]{7,}", line):
                continue

            # Ignore obvious location lines
            if "," in line:
                continue

            # Must look like a name
            if re.fullmatch(name_pattern, line):

                words = line.lower().split()

                # Reject technical/section phrases
                if not any(word in skip_words for word in words):

                    names.append(line.title())
                    break

        # ===== LOCATIONS: CITY, STATE =====
        locations = []

        # Check first 500 chars
        text_short = text[:500]
        lines_short = text_short.split("\n")

        for line in lines_short[:10]:
            line = line.strip()

            if "," not in line:
                continue

            # Remove phone/email/URLs from line
            line_clean = re.sub(r"\+?\d[\d\s().-]{7,}", "", line)  # Remove phones
            line_clean = re.sub(r"\S+@\S+", "", line_clean)  # Remove emails
            line_clean = re.sub(r"linkedin\.\S+", "", line_clean)  # Remove LinkedIn
            line_clean = line_clean.replace("|", "")  # Remove pipes
            line_clean = line_clean.strip()

            # Pattern: City, State OR City, State, Country
            # More flexible - allows 2 or 3 parts
            if re.match(r"^[A-Z][a-z\s]+,\s*[A-Z][a-z\s]+(?:,\s*[A-Z][a-z\s]+)?$", line_clean):
                # Make sure not a skill
                if not any(
                    x in line_clean.lower()
                    for x in ["data", "power", "sql", "python", "analytics"]
                ):
                    locations.append(line_clean)
                    break  # Take first match
                

        # ===== EMAILS: REGEX (works ANY format) =====
        emails = self.extract_emails(text)

        # ===== PHONES: REGEX (works ANY format) =====
        phones = self._format_phones(self._dedupe_phones(self.extract_phones(text)))

        # ===== COMPANIES: KEYWORD PATTERNS (works ANY format) =====
        companies = self.extract_companies_regex(text)

        # ===== SKILLS: KEYWORD MATCHING (works ANY format) =====
        skills = self.extract_skills(text)

        # ===== YEARS: REGEX (works ANY format) =====
        years = self.extract_years(text)

        # ===== EXPERIENCE: PATTERN MATCHING =====
        experience = self.extract_experience(text)

        return {
            'names': names,
            'emails': emails,
            'phones': phones,
            'companies': companies,
            'locations': locations,
            'skills': skills,
            'years': years,
            'experience': experience
        }

    # ==================== HYBRID LAYER ====================
    _SECTION_WORDS = {"professional summary", "summary", "objective", "career objective",
                      "skills", "technical skills", "education", "experience", "projects",
                      "certifications", "profile", "work experience", "languages"}
    _VENDOR_WORDS = {"apache", "google", "amazon", "microsoft", "ibm"}
    _EDU_WORDS = ("university", "college", "institute", "school", "academy", "b.tech", "m.tech")

    def _model_entities(self, text):
        """Run the trained model and return {label: [validated entity strings]}."""
        found = {"PERSON": [], "ORG": [], "JOB_TITLE": [], "GPE": [], "DATE": []}
        if self.model is None:
            return found
        doc = self.model(text[:100000])
        skill_words = {s.lower() for s in self._known_skills()}
        for ent in doc.ents:
            t = re.sub(r"\s+", " ", ent.text).strip(" ,.;:|-\u2022")
            if not self._valid_entity(ent.label_, t, skill_words):
                continue
            if t.lower() not in [x.lower() for x in found[ent.label_]]:
                found[ent.label_].append(t)
        return found

    def _known_skills(self):
        return list(self._SKILLS)

    def _valid_entity(self, label, t, skill_words):
        """Reject entities that fail basic sanity checks (post-filter)."""
        words = t.split()
        if not t or len(t) < 2 or len(words) > 6:
            return False
        if "@" in t or "\n" in t or "http" in t.lower() or "linkedin" in t.lower():
            return False
        if label in ("ORG", "JOB_TITLE") and t.lower() in self._SECTION_WORDS:
            return False
        if label == "PERSON":
            return 2 <= len(words) <= 4 and not re.search(r"\d", t) and t[0].isupper()
        if label == "ORG":
            low = t.lower()
            return (not re.search(r"\d{3,}", t) and low not in skill_words
                    and not any(w in low for w in self._EDU_WORDS))
        if label == "GPE":
            return not re.search(r"\d", t) and len(words) <= 3 and t.lower() not in skill_words
        if label == "JOB_TITLE":
            return not re.search(r"\d", t) and len(words) <= 5
        if label == "DATE":
            return bool(re.search(r"(19|20)\d{2}", t))
        return True

    @staticmethod
    def _merge_unique(primary, secondary):
        """Merge two lists case-insensitively; when one entry contains another keep the longer."""
        out = []
        for item in list(primary) + list(secondary):
            low = item.lower()
            replaced = False
            for i, existing in enumerate(out):
                el = existing.lower()
                if low == el or low in el:
                    replaced = True
                    break
                if el in low:
                    out[i] = item
                    replaced = True
                    break
            if not replaced:
                out.append(item)
        return out

    def extract_all(self, text):
        """Hybrid extraction: rules for structured fields, trained model for fuzzy ones."""
        result = self._extract_all_rules(text)
        if self.model is None:
            return result

        ents = self._model_entities(text)

        # Name: trust the rule result if present (strict top-of-resume pattern),
        # otherwise take the first model PERSON found.
        if not result["names"] and ents["PERSON"]:
            result["names"] = [ents["PERSON"][0]]

        # Companies / locations: union of rules and model, de-duplicated.
        # Rule-based company output sometimes picks up skill names; drop those.
        skill_words = {x.lower() for x in self._known_skills()} | self._VENDOR_WORDS
        rule_companies = [c for c in result["companies"]
                          if not all(w.lower() in skill_words for w in c.split())
                          and c.lower() not in self._SECTION_WORDS]
        exp_companies = []
        for entry in result["experience"]:
            m = re.search(r" at (.+?) \(", entry)
            if m:
                exp_companies.append(m.group(1))
        result["companies"] = self._merge_unique(exp_companies + rule_companies, ents["ORG"])
        result["locations"] = self._merge_unique(result["locations"], ents["GPE"])

        # Experience: structured rule output stays; if rules found nothing,
        # fall back to job titles the model detected.
        if not result["experience"] and ents["JOB_TITLE"]:
            result["experience"] = ents["JOB_TITLE"][:5]

        return result

