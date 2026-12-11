from unittest.mock import patch

from services.ai_history_service import (
    save_generation,
    fetch_ai_history,
    fetch_ai_generation,
    remove_ai_generation
)


def create_ai_result():

    return {
        "success": True,
        "request_id": 10,
        "task": "summary",
        "provider": "Google Gemini",
        "model": "test-model",
        "data": {
            "summary": "Example summary."
        },
        "usage": {
            "total_tokens": 100
        }
    }


def test_save_requires_user():

    result = save_generation(
        None,
        create_ai_result(),
        "Summary"
    )

    assert not result["success"]


def test_save_requires_success():

    result = save_generation(
        1,
        {"success": False},
        "Summary"
    )

    assert not result["success"]


def test_save_requires_tracked_request():

    data = create_ai_result()

    data.pop("request_id")

    result = save_generation(
        1,
        data,
        "Summary"
    )

    assert not result["success"]


def test_empty_history_title():

    result = save_generation(
        1,
        create_ai_result(),
        ""
    )

    assert not result["success"]


@patch(
    "services.ai_history_service.save_ai_generation",
    return_value=20
)
def test_successful_generation_save(mock_save):

    result = save_generation(
        1,
        create_ai_result(),
        "Summary"
    )

    assert result["success"]

    assert result["generation_id"] == 20


@patch(
    "services.ai_history_service.save_ai_generation",
    return_value=20
)
def test_raw_prompt_not_saved(mock_save):

    response = create_ai_result()

    response["prompt"] = "Private prompt"

    response["original_content"] = "Original resume"

    save_generation(
        1,
        response,
        "Summary"
    )

    report = mock_save.call_args.args[3]

    assert "prompt" not in report

    assert "original_content" not in report


@patch(
    "services.ai_history_service.save_ai_generation",
    return_value=None
)
def test_unauthorized_generation_save(mock_save):

    result = save_generation(
        2,
        create_ai_result(),
        "Summary"
    )

    assert not result["success"]


@patch(
    "services.ai_history_service.get_ai_generations",
    return_value=[]
)
def test_empty_ai_history(mock_history):

    result = fetch_ai_history(1)

    assert result["success"]

    assert result["records"] == []


@patch(
    "services.ai_history_service.get_ai_generation",
    return_value=None
)
def test_unauthorized_generation_fetch(mock_fetch):

    result = fetch_ai_generation(
        2,
        20
    )

    assert not result["success"]


@patch(
    "services.ai_history_service.delete_ai_generation",
    return_value=True
)
def test_generation_deletion(mock_delete):

    result = remove_ai_generation(
        1,
        20
    )

    assert result["success"]


@patch(
    "services.ai_history_service.delete_ai_generation",
    return_value=False
)
def test_unauthorized_generation_delete(mock_delete):

    result = remove_ai_generation(
        2,
        20
    )

    assert not result["success"]


@patch(
    "services.ai_history_service.save_ai_generation",
    side_effect=RuntimeError("Database unavailable")
)
def test_history_database_failure(mock_save):

    result = save_generation(
        1,
        create_ai_result(),
        "Summary"
    )

    assert not result["success"]