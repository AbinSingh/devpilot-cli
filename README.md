# DevPilot CLI — v0.1

An interactive local coding-assistant CLI for Windows Terminal, powered by an Azure GPT-4.1 deployment.

## Requirements

- Windows 10/11 and PowerShell
- Python 3.10+
- [uv](https://docs.astral.sh/uv/)
- An Azure OpenAI / Microsoft Foundry endpoint, API key, and model deployment

## Setup (PowerShell)

```powershell
# Change to the extracted project directory
cd devpilot-v0.1

# Install dependencies and the local CLI
uv sync

# Create your local environment file
Copy-Item .env.example .env

# Edit .env and fill in your endpoint, key, and deployment name
notepad .env

# Launch the CLI
uv run devpilot
```

You can also run `uv run devpilot --help` or `uv run devpilot --version`.

## Configuration

`AZURE_OPENAI_ENDPOINT` is the resource endpoint from your Azure resource / Foundry deployment details. Do not include `/openai/v1/`; DevPilot adds that path.

Examples:
- `https://my-resource.openai.azure.com`
- `https://my-resource.services.ai.azure.com`

`AZURE_OPENAI_DEPLOYMENT` must exactly match the deployment name shown in Azure. It may be named `gpt-4.1`, but it could also be a custom name such as `devpilot-gpt41`.

Keep `.env` private. Never commit it or paste the API key into source code.

## v0.1 scope

- Interactive prompt loop
- Azure OpenAI v1 API connection
- Conversation history for the current CLI session
- Streaming assistant responses
- Graceful exit and basic API error messages

No local file access or command execution is enabled in this version. Those will be introduced as explicit, permission-checked tools in the next milestone.
