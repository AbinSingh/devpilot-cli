from openai import OpenAI

from devpilot.config import Settings


def create_azure_client(settings: Settings) -> OpenAI:
    endpoint = settings.azure_openai_endpoint.rstrip("/")

    return OpenAI(
        api_key=settings.azure_openai_api_key.get_secret_value(),
        base_url=f"{endpoint}/",
    )