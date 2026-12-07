import json
from pathlib import Path
from functools import lru_cache

import spacy
from spacy.matcher import PhraseMatcher
from spacy.util import filter_spans

from utils.text_processor import (
    clean_text,
    extract_contact_information,
    detect_sections
)


BASE_DIR = Path(__file__).resolve().parent.parent

SKILLS_PATH = BASE_DIR / "data" / "skills.json"


# Load skill knowledge base
@lru_cache(maxsize=1)
def load_skill_database():

    with open(
        SKILLS_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# Initialize NLP engine
@lru_cache(maxsize=1)
def initialize_nlp():

    nlp = spacy.blank("en")

    matcher = PhraseMatcher(
        nlp.vocab,
        attr="LOWER"
    )

    skill_database = load_skill_database()

    skill_mapping = {}

    for category, skills in skill_database.items():

        for skill, aliases in skills.items():

            label = f"{category}::{skill}"

            patterns = [
                nlp.make_doc(alias)
                for alias in aliases
            ]

            matcher.add(label, patterns)

            skill_mapping[label] = {
                "name": skill,
                "category": category
            }

    return nlp, matcher, skill_mapping


# Extract unique skills from text
def extract_skills(text):

    nlp, matcher, skill_mapping = initialize_nlp()

    text = clean_text(text)

    doc = nlp(text)

    matches = matcher(doc)

    spans = [
        doc[start:end].as_span()
        if False else doc[start:end]

        for match_id, start, end in matches
    ]

    # Assign labels to matched phrases
    labeled_spans = [

        spacy.tokens.Span(
            doc,
            start,
            end,
            label=match_id
        )

        for match_id, start, end in matches
    ]

    # Prefer longer overlapping skill matches
    filtered_spans = filter_spans(labeled_spans)

    detected_skills = {}

    for span in filtered_spans:

        skill = skill_mapping[span.label_]

        category = skill["category"]

        detected_skills.setdefault(
            category,
            set()
        ).add(skill["name"])

    return {

        category: sorted(skills)

        for category, skills
        in detected_skills.items()
    }


# Generate text statistics
def get_text_statistics(text):

    nlp, _, _ = initialize_nlp()

    doc = nlp(text)

    tokens = [
        token.text

        for token in doc

        if not token.is_space
        and not token.is_punct
    ]

    meaningful_tokens = [
        token.lower_

        for token in doc

        if token.is_alpha
        and not token.is_stop
    ]

    return {
        "token_count": len(tokens),
        "unique_words": len(set(meaningful_tokens)),
        "meaningful_word_count": len(meaningful_tokens),
        "line_count": len(text.splitlines())
    }


# Process resume using NLP
def analyze_resume_text(raw_text):

    cleaned_text = clean_text(raw_text)

    if not cleaned_text:

        return {
            "success": False,
            "message": "No readable resume content found."
        }

    contacts = extract_contact_information(
        cleaned_text
    )

    sections = detect_sections(cleaned_text)

    # Exclude professional URLs from skill matching
    skill_text = cleaned_text

    for link in contacts["links"]:

        original_link = link.removeprefix(
            "https://"
        ).removeprefix("http://")

        skill_text = skill_text.replace(
            link,
            " "
        )

        skill_text = skill_text.replace(
            original_link,
            " "
        )

    for email in contacts["emails"]:

        skill_text = skill_text.replace(
            email,
            " "
        )

    categorized_skills = extract_skills(
        skill_text
    )

    all_skills = sorted({

        skill

        for skills in categorized_skills.values()

        for skill in skills
    })

    soft_skills = categorized_skills.get(
        "Soft Skills",
        []
    )

    technical_skills = [

        skill for skill in all_skills

        if skill not in soft_skills
    ]

    statistics = get_text_statistics(
        cleaned_text
    )

    return {
        "success": True,
        "message": "Resume intelligence analysis completed.",
        "cleaned_text": cleaned_text,
        "contacts": contacts,
        "sections": sections,
        "skills": all_skills,
        "categorized_skills": categorized_skills,
        "technical_skills": technical_skills,
        "soft_skills": soft_skills,
        "total_skills": len(all_skills),
        "total_sections": len([
            section for section in sections
            if section != "header"
        ]),
        "statistics": statistics
    }