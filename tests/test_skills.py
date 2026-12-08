"""Tests for skill extraction: clean display names and no false matches on common words."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import pytest
from ner import ResumeNER


@pytest.fixture(scope="module")
def ner():
    return ResumeNER()


def test_skill_names_are_cleanly_cased(ner):
    skills = ner.extract_skills("sql, aws, power bi, postgresql")
    assert skills == ["SQL", "AWS", "Power BI", "PostgreSQL"]


def test_skills_follow_order_of_appearance(ner):
    assert ner.extract_skills("Docker then Python then SQL") == ["Docker", "Python", "SQL"]


def test_ordinary_words_are_not_skills(ner):
    assert ner.extract_skills("We go to the shop and rest at home") == []


def test_ambiguous_names_count_when_written_as_skills(ner):
    skills = ner.extract_skills("Tools: Go, REST APIs")
    assert "Go" in skills and "REST" in skills


def test_bare_r_only_counts_inside_a_list(ner):
    assert "R" not in ner.extract_skills("Worked in the R&D team")
    assert "R" in ner.extract_skills("Skills: Python, R, SQL")


def test_dbt_keeps_lowercase_spelling(ner):
    assert ner.extract_skills("Tools: dbt, Airflow") == ["dbt", "Airflow"]
