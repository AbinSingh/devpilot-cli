from collections.abc import Iterator

from openai import OpenAI

SYSTEM_PROMPT = (
    "You are DevPilot, a helpful AI software engineering assistant. "
    "For this initial version, you can explain and generate code in the conversation, "
    "but you cannot read or write local files or execute commands. "
    "When suggesting code changes, state the file name and provide complete, usable code "
    "where practical. Never claim to have modified or executed files."
)


class CodingAgent:
    def __init__(self, client: OpenAI, deployment: str) -> None:
        self.client = client
        self.deployment = deployment
        self.messages: list[dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def ask_streaming(self, prompt: str) -> Iterator[str]:
        self.messages.append({"role": "user", "content": prompt})

        stream = self.client.responses.create(
            model=self.deployment,
            input=self.messages,
            stream=True,
        )

        assistant_parts: list[str] = []
        for event in stream:
            if event.type == "response.output_text.delta":
                assistant_parts.append(event.delta)
                yield event.delta

        self.messages.append(
            {"role": "assistant", "content": "".join(assistant_parts)}
        )
