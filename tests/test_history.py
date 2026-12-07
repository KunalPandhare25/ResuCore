
import hashlib

import pytest

from services.nlp_service import analyze_resume_text

from services.profile_service import (
    build_professional_profile
)

from services.resume_history_service import (
    prepare_resume_record,
    save_analysis,
    fetch_history,
    fetch_analysis,
    remove_analysis
)


# Create sample extraction and analysis
def create_sample_data():

    text = """
    Example Person

    SKILLS
    Python, React.js, MySQL

    EDUCATION
    Bachelor of Engineering
    Information Technology
    """

    extraction = {
        "success": True,
        "filename": "example_resume.pdf",
        "file_type": "PDF",
        "file_size": 1024,
        "word_count": len(text.split()),
        "raw_text": text
    }

    analysis = analyze_resume_text(text)

    analysis["professional_profile"] = (
        build_professional_profile(
            analysis
        )
    )

    file_hash = hashlib.sha256(
        b"sample resume content"
    ).hexdigest()

    return extraction, analysis, file_hash


# Test database record preparation
def test_prepare_resume_record():

    extraction, analysis, file_hash = (
        create_sample_data()
    )

    record = prepare_resume_record(
        extraction,
        analysis,
        file_hash
    )

    assert record["file_name"] == (
        "example_resume.pdf"
    )

    assert record["file_type"] == "PDF"

    assert record["file_hash"] == file_hash

    assert record["total_skills"] == 3

    assert "professional_profile" in (
        record["analysis"]
    )


# Test invalid file fingerprint
def test_invalid_file_hash():

    extraction, analysis, _ = (
        create_sample_data()
    )

    with pytest.raises(ValueError):

        prepare_resume_record(
            extraction,
            analysis,
            "invalid_hash"
        )


# Test unsuccessful extraction
def test_invalid_extraction():

    extraction, analysis, file_hash = (
        create_sample_data()
    )

    extraction["success"] = False

    with pytest.raises(ValueError):

        prepare_resume_record(
            extraction,
            analysis,
            file_hash
        )


# Test missing professional profile
def test_missing_profile():

    extraction, analysis, file_hash = (
        create_sample_data()
    )

    analysis.pop("professional_profile")

    with pytest.raises(ValueError):

        prepare_resume_record(
            extraction,
            analysis,
            file_hash
        )


# Test unauthenticated saving
def test_unauthenticated_save():

    extraction, analysis, file_hash = (
        create_sample_data()
    )

    response = save_analysis(
        None,
        extraction,
        analysis,
        file_hash
    )

    assert not response["success"]


# Test unauthenticated history
def test_unauthenticated_history():

    response = fetch_history(None)

    assert not response["success"]

    assert response["records"] == []


# Test unauthenticated retrieval
def test_unauthenticated_retrieval():

    response = fetch_analysis(
        None,
        1
    )

    assert not response["success"]


# Test unauthenticated deletion
def test_unauthenticated_deletion():

    response = remove_analysis(
        None,
        1
    )

    assert not response["success"]


# Test saving through repository
def test_save_analysis(monkeypatch):

    extraction, analysis, file_hash = (
        create_sample_data()
    )

    def fake_save(user_id, record):

        assert user_id == 1

        assert record["file_hash"] == file_hash

        return 100

    monkeypatch.setattr(
        "services.resume_history_service.save_resume_analysis",
        fake_save
    )

    response = save_analysis(
        1,
        extraction,
        analysis,
        file_hash
    )

    assert response["success"]

    assert response["analysis_id"] == 100


# Test database failure handling
def test_save_database_failure(monkeypatch):

    extraction, analysis, file_hash = (
        create_sample_data()
    )

    def fake_save(user_id, record):

        raise RuntimeError(
            "Database unavailable"
        )

    monkeypatch.setattr(
        "services.resume_history_service.save_resume_analysis",
        fake_save
    )

    response = save_analysis(
        1,
        extraction,
        analysis,
        file_hash
    )

    assert not response["success"]
