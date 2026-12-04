"""
Resume template generator.

Each template function builds a full resume as plain text AND returns the
exact character-offset spans of every entity it inserted (name, email,
phone, location, company, job title, skill, date). Because WE insert the
values, the labels are exact ground truth -- no manual annotation needed.

Templates A-F are used for TRAINING.
Templates G-H are held out entirely and used only for TESTING generalization
to formats the model has never seen during training.
"""
import random
from . import pools


class TextBuilder:
    """Helper to build text while tracking entity spans at the same time."""

    def __init__(self):
        self.text = ""
        self.entities = []

    def add(self, s):
        """Add plain text with no label."""
        self.text += s
        return self

    def add_entity(self, s, label):
        """Add text and record it as an entity span."""
        start = len(self.text)
        self.text += s
        end = len(self.text)
        self.entities.append((start, end, label))
        return self

    def build(self):
        return self.text, self.entities


def _header(b, first, last, city, state, phone, email, sep=" | "):
    b.add_entity(f"{first} {last}", "PERSON").add("\n")
    b.add_entity(city, "GPE").add(", ").add_entity(state, "GPE")
    b.add(sep).add_entity(phone, "PHONE")
    b.add(sep).add_entity(email, "EMAIL")
    b.add("\n")


def _skills_line(b, skills, sep=" | "):
    for i, sk in enumerate(skills):
        if i > 0:
            b.add(sep)
        b.add_entity(sk, "SKILL")
    b.add("\n")


# ============== TRAINING TEMPLATES (A-F) ==============

def template_A_pipe(domain_key=None):
    """Title | Company, City, State | Dates"""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last))
    b.add("\nTECHNICAL SKILLS\n")
    _skills_line(b, random.sample(domain["skills"], min(6, len(domain["skills"]))))
    b.add("\nPROFESSIONAL EXPERIENCE\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        ecity, estate = pools.random_location()
        start, end = pools.random_date_range()
        b.add_entity(title, "JOB_TITLE").add(" | ")
        b.add_entity(company, "ORG").add(f", {ecity}, {estate} | ")
        b.add_entity(f"{start} - {end}", "DATE").add("\n")
    return b.build()


def template_B_bullet(domain_key=None):
    """Title • Company • Dates"""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last), sep=" • ")
    b.add("\nSKILLS\n")
    _skills_line(b, random.sample(domain["skills"], min(6, len(domain["skills"]))), sep=" • ")
    b.add("\nWORK EXPERIENCE\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        start, end = pools.random_date_range()
        b.add_entity(title, "JOB_TITLE").add(" • ")
        b.add_entity(company, "ORG").add(" • ")
        b.add_entity(f"{start} - {end}", "DATE").add("\n")
    return b.build()


def template_C_dash(domain_key=None):
    """Title - Company - Dates"""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last), sep=" - ")
    b.add("\nKEY SKILLS\n")
    _skills_line(b, random.sample(domain["skills"], min(6, len(domain["skills"]))), sep=", ")
    b.add("\nEMPLOYMENT HISTORY\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        start, end = pools.random_date_range()
        b.add_entity(title, "JOB_TITLE").add(" - ")
        b.add_entity(company, "ORG").add(" - ")
        b.add_entity(f"{start} - {end}", "DATE").add("\n")
    return b.build()


def template_D_twoline(domain_key=None):
    """Title on one line, Company | City, State | Dates on next"""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last))
    b.add("\nSKILLS: ")
    _skills_line(b, random.sample(domain["skills"], min(5, len(domain["skills"]))), sep=", ")
    b.add("\nPROFESSIONAL EXPERIENCE\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        ecity, estate = pools.random_location()
        start, end = pools.random_date_range()
        b.add_entity(title, "JOB_TITLE").add("\n")
        b.add_entity(company, "ORG").add(f", {ecity}, {estate}  ")
        b.add_entity(f"{start} - {end}", "DATE").add("\n")
    return b.build()


def template_E_narrative(domain_key=None):
    """Narrative/paragraph style sentences."""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last))
    b.add("\nSKILLS: ")
    _skills_line(b, random.sample(domain["skills"], min(5, len(domain["skills"]))), sep=", ")
    b.add("\nEXPERIENCE\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        start, end = pools.random_date_range()
        b.add("Worked as a ").add_entity(title, "JOB_TITLE").add(" at ")
        b.add_entity(company, "ORG").add(" from ")
        b.add_entity(f"{start} to {end}", "DATE").add(".\n")
    return b.build()


def template_F_functional(domain_key=None):
    """Functional/skills-first format with minimal work history lines."""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last))
    b.add("\nKEY SKILLS\n")
    _skills_line(b, random.sample(domain["skills"], min(7, len(domain["skills"]))), sep=" | ")
    b.add("\nWORK HISTORY\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        start, end = pools.random_date_range()
        b.add_entity(title, "JOB_TITLE").add(", ")
        b.add_entity(company, "ORG").add(" (")
        b.add_entity(f"{start}-{end}", "DATE").add(")\n")
    return b.build()


# ============== HELD-OUT TEST TEMPLATES (G-H) — never seen in training ==============

def template_G_tabular(domain_key=None):
    """Tab/aligned table-like format."""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last), sep="   ")
    b.add("\nCORE COMPETENCIES\n")
    _skills_line(b, random.sample(domain["skills"], min(6, len(domain["skills"]))), sep="  |  ")
    b.add("\nCAREER HISTORY\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        start, end = pools.random_date_range()
        b.add_entity(title, "JOB_TITLE").add("\t")
        b.add_entity(company, "ORG").add("\t")
        b.add_entity(f"{start} to {end}", "DATE").add("\n")
    return b.build()


def template_H_reverse(domain_key=None):
    """Dates first, reverse order: 'Date: Title, Company (City, State)'"""
    domain_key = domain_key or pools.random_domain()
    domain = pools.JOB_DOMAINS[domain_key]
    first, last = pools.random_name()
    city, state = pools.random_location()
    b = TextBuilder()
    _header(b, first, last, city, state, pools.random_phone(), pools.random_email(first, last), sep=", ")
    b.add("\nSKILL SET\n")
    _skills_line(b, random.sample(domain["skills"], min(6, len(domain["skills"]))), sep="; ")
    b.add("\nROLES\n")
    for _ in range(random.randint(2, 3)):
        title = random.choice(domain["titles"])
        company = pools.random_company()
        ecity, estate = pools.random_location()
        start, end = pools.random_date_range()
        b.add_entity(f"{start}-{end}", "DATE").add(": ")
        b.add_entity(title, "JOB_TITLE").add(", ")
        b.add_entity(company, "ORG").add(f" ({ecity}, {estate})\n")
    return b.build()


TRAIN_TEMPLATES = [template_A_pipe, template_B_bullet, template_C_dash,
                    template_D_twoline, template_E_narrative, template_F_functional]

HELDOUT_TEST_TEMPLATES = [template_G_tabular, template_H_reverse]
