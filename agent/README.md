# A2UI Starter Agent

Python agent backend for the A2UI Angular Starter project.

## Features

- LLM-powered agent with Google ADK
- A2UI response generation
- Demo tools for component catalog and information
- HTTP-based A2A protocol support

## Setup

```bash
# Create environment and install dependencies
uv sync

# Configure your API key
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Run the agent
uv run .
```

## Configuration

Set the following environment variables in `.env`:

- `GOOGLE_API_KEY`: Your Google AI API key
- `LITELLM_MODEL`: The model to use (default: `gemini/gemini-2.0-flash-exp`)

## API Endpoints

- `GET /`: Agent card (capabilities)
- `POST /`: Send message to agent (A2A protocol)
