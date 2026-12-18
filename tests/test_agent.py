from devpilot.agent import CodingAgent


class FakeEvent:
    def __init__(self, event_type, delta=""):
        self.type = event_type
        self.delta = delta


class FakeResponses:
    def create(self, **kwargs):
        assert kwargs["stream"] is True
        return iter([
            FakeEvent("response.output_text.delta", "Hello "),
            FakeEvent("response.output_text.delta", "from DevPilot!"),
            FakeEvent("response.completed"),
        ])


class FakeClient:
    def __init__(self):
        self.responses = FakeResponses()


def test_agent_streams_and_stores_conversation():
    agent = CodingAgent(FakeClient(), "test-deployment")

    response = "".join(agent.ask_streaming("Say hello"))

    assert response == "Hello from DevPilot!"
    assert agent.messages[-2] == {"role": "user", "content": "Say hello"}
    assert agent.messages[-1] == {
        "role": "assistant",
        "content": "Hello from DevPilot!",
    }
