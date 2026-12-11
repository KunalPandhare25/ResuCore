
from services.ai_service import (
    generate_ai_content
)

from utils.ai_config import (
    validate_ai_config
)


# Check Gemini configuration and API
def main():

    print("Checking Gemini configuration...")

    configuration = validate_ai_config()

    if not configuration["success"]:

        print(configuration["message"])

        raise SystemExit(1)

    print("Configuration is valid.")

    print(
        "Configured model:",
        configuration["model"]
    )

    print("\nTesting Gemini generation...")

    result = generate_ai_content(
        prompt=(
            "Explain what Python programming is "
            "in one short professional sentence."
        ),
        consent=True
    )

    if not result["success"]:

        print("\nAI connection failed.")

        print(
            "Error type:",
            result["error_type"]
        )

        print(
            "Message:",
            result["message"]
        )

        raise SystemExit(1)

    print("\nGemini connected successfully.")

    print(
        "Provider:",
        result["provider"]
    )

    print(
        "Model:",
        result["model"]
    )

    print(
        "\nGenerated response:"
    )

    print(result["content"])

    print(
        "\nToken usage:"
    )

    print(result["usage"])


if __name__ == "__main__":

    main()
