# A2UI Angular Starter

A complete, production-ready starter project demonstrating the **A2UI (Agent-to-UI) protocol** with an Angular frontend and Python agent backend.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERACTION                               │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         ANGULAR CLIENT (Frontend)                        │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────────────────┐ │
│  │   App.ts    │───▶│ A2UIClient   │───▶│    MessageProcessor         │ │
│  │  (User UI)  │    │  (Transport) │    │  (Surface Management)       │ │
│  └─────────────┘    └──────────────┘    └─────────────────────────────┘ │
│         ▲                                              │                 │
│         │                                              ▼                 │
│         │                                    ┌─────────────────┐         │
│         └────────────────────────────────────│  <a2ui-surface> │         │
│                                              │   (Renderer)    │         │
│                                              └─────────────────┘         │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                          HTTP POST /a2a
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         PYTHON AGENT (Backend)                           │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────────────────┐ │
│  │  A2A Server │───▶│AgentExecutor │───▶│       DemoAgent             │ │
│  │  (__main__) │    │(Request/Resp)│    │  (LLM + Tools)              │ │
│  └─────────────┘    └──────────────┘    └─────────────────────────────┘ │
│                                                        │                 │
│                                                        ▼                 │
│                                              ┌─────────────────┐         │
│                                              │   LLM (Gemini,  │         │
│                                              │   GPT-4, Claude)│         │
│                                              └─────────────────┘         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Folder Structure

```
a2ui-angular-starter/
├── package.json                    # Workspace scripts (npm run dev)
├── README.md                       # This file
├── .gitignore
│
├── packages/                       # Self-contained dependencies
│   ├── lit-core/                   # @a2ui/lit - Core types & utilities
│   ├── angular-renderer/           # @a2ui/angular - Angular components
│   └── a2ui-agent/                 # Python A2UI extension utilities
│
├── client/                         # Angular Frontend
│   ├── angular.json                # Angular CLI configuration
│   ├── package.json                # Frontend dependencies
│   ├── tsconfig.json               # TypeScript configuration
│   ├── proxy.conf.json             # Dev server proxy to agent
│   └── src/
│       ├── index.html              # HTML entry point
│       ├── main.ts                 # Angular bootstrap
│       ├── styles.css              # Global styles
│       └── app/
│           ├── app.ts              # Root component (form + surfaces)
│           ├── app.html            # Root template
│           ├── app.css             # Root styles
│           ├── app.config.ts       # provideA2UI() configuration
│           │
│           ├── core/               # Core services
│           │   ├── index.ts
│           │   └── services/
│           │       └── a2ui-client.service.ts  # Transport layer
│           │
│           └── a2ui/               # A2UI customization layer
│               ├── index.ts
│               ├── catalog/
│               │   └── index.ts    # Custom component extensions
│               └── theme/
│                   └── theme.ts    # Theme configuration
│
└── agent/                          # Python Backend
    ├── pyproject.toml              # Python dependencies
    ├── .env.example                # Environment template
    └── agent/
        ├── __init__.py
        ├── __main__.py             # A2A server entry point
        ├── agent.py                # LLM agent with tools
        ├── agent_executor.py       # Request/response handling
        │
        ├── tools/                  # Agent tools
        │   ├── __init__.py
        │   └── demo_tools.py       # get_demo_info(), get_component_catalog()
        │
        └── prompts/                # LLM prompts
            ├── __init__.py
            ├── system_prompt.py    # UI and text mode prompts
            └── a2ui_examples.py    # A2UI JSON examples for LLM
```

> **Note**: This is a fully self-contained starter. The `packages/` folder contains all A2UI dependencies locally, making it portable and usable outside the main A2UI repository.

## Quick Start

### Prerequisites
- **Node.js 22+** (use `nvm use 22` if you have nvm)
- **Python 3.11+**
- **[uv](https://github.com/astral-sh/uv)** - Fast Python package manager

### 1. Configure Environment

```bash
cd a2ui-angular-starter/agent
cp .env.example .env
# Edit .env and add your API key:
# GOOGLE_API_KEY=your-api-key-here
```

### 2. Build Internal Packages

The A2UI packages need to be built before running the client:

```bash
cd a2ui-angular-starter

# Build lit-core (core types and utilities)
cd packages/lit-core
npm install
npm run build
cd ../..

# Build angular-renderer (Angular components)
cd packages/angular-renderer
npm install
npm run build
cd ../..
```

### 3. Install Client and Agent Dependencies

```bash
# Install Angular client dependencies
cd client
npm install
cd ..

# Install Python agent dependencies (creates .venv automatically)
cd agent
uv sync
cd ..
```

### 4. Run the Servers

You need to run both servers in separate terminals:

**Terminal 1 - Start the Python Agent (port 10002):**
```bash
cd a2ui-angular-starter/agent
source .venv/bin/activate
python -m agent
```

You should see:
```
🚀 A2UI Demo Agent starting at http://localhost:10002
📖 Agent card available at http://localhost:10002/.well-known/agent.json
🔌 A2A endpoint: POST http://localhost:10002/
```

**Terminal 2 - Start the Angular Client (port 4200):**
```bash
cd a2ui-angular-starter/client
nvm use 22  # If using nvm
npm start
```

You should see:
```
➜  Local:   http://localhost:4200/
```

> **Note:** Make sure the agent is running before using the client, or you'll get connection errors.

### 5. Open the Demo

Navigate to http://localhost:4200 and try:
- "Tell me about A2UI"
- "What components are available?"
- "Explain data binding"

## How It Works

### 1. User Input → Transport
The user enters a query in the Angular app. The `A2UIClient` service sends it to the Python agent via HTTP POST using the **A2A JSON-RPC 2.0 protocol**.

Request format:
```json
{
  "jsonrpc": "2.0",
  "method": "message/send",
  "id": "1",
  "params": {
    "message": {
      "messageId": "msg-123",
      "role": "user",
      "parts": [{ "kind": "text", "text": "Tell me about A2UI" }],
      "extensions": ["https://a2ui.org/a2a-extension/a2ui/v0.8"]
    }
  }
}
```

### 2. Agent Processing
The `AgentExecutor` receives the request and routes it to the `DemoAgent`. The agent:
- Calls tools to gather information
- Sends the query + tool results to the LLM
- Receives a response with A2UI JSON

### 3. A2UI Response Parsing
The agent's response includes:
```
Conversational text here
---a2ui_JSON---
[{"beginRendering": ...}, {"surfaceUpdate": ...}, {"dataModelUpdate": ...}]
```

The `AgentExecutor` splits this and creates A2A message parts.

### 4. Client Rendering
The Angular client receives the A2UI messages. The `MessageProcessor`:
- Creates surfaces from `beginRendering`
- Updates components from `surfaceUpdate`
- Populates data from `dataModelUpdate`

The `<a2ui-surface>` component renders the UI dynamically.

### 5. User Actions
When users click buttons, the action is sent back to the agent with context, allowing for conversational follow-ups.

## Extending the Project

### Adding Custom Components

1. Create a component extending `DynamicComponent`:

```typescript
// client/src/app/a2ui/catalog/custom-chart.ts
import { Component } from '@angular/core';
import { DynamicComponent } from '@a2ui/angular';

@Component({
  selector: 'custom-chart',
  template: `<div>Chart: {{ componentSpec | json }}</div>`,
})
export class CustomChart extends DynamicComponent {}
```

2. Register in the catalog:

```typescript
// client/src/app/a2ui/catalog/index.ts
import { CustomChart } from './custom-chart';

export const extendedCatalog: Partial<Catalog> = {
  Chart: () => CustomChart,
};
```

### Adding Agent Tools

1. Create a tool function:

```python
# agent/agent/tools/my_tools.py
def my_custom_tool(param: str, tool_context: ToolContext) -> str:
    """Docstring becomes the tool description for the LLM."""
    result = do_something(param)
    return json.dumps(result)
```

2. Add to agent tools:

```python
# agent/agent/agent.py
from agent.tools.my_tools import my_custom_tool

return LlmAgent(
    ...
    tools=[get_demo_info, get_component_catalog, my_custom_tool],
)
```

### Customizing the Theme

Edit `client/src/app/a2ui/theme/theme.ts` to change component styling:

```typescript
const Card = {
  'layout-p-6': true,           // More padding
  'border-br-16': true,         // Rounder corners
  'behavior-sha-2': true,       // Stronger shadow
};
```

### Using Different LLM Models

Set the `LITELLM_MODEL` environment variable:

```bash
# Gemini (default)
LITELLM_MODEL=gemini/gemini-2.5-flash

# OpenAI
LITELLM_MODEL=openai/gpt-4o
OPENAI_API_KEY=your-key

# Anthropic
LITELLM_MODEL=anthropic/claude-3-opus
ANTHROPIC_API_KEY=your-key
```

## Key Files Reference

| File | Purpose |
|------|---------|
| `client/src/app/app.config.ts` | Configures A2UI with catalog and theme |
| `client/src/app/core/services/a2ui-client.service.ts` | Handles HTTP transport to agent |
| `agent/agent/__main__.py` | A2A server setup with CORS |
| `agent/agent/agent_executor.py` | Parses requests, formats A2UI responses |
| `agent/agent/agent.py` | LLM agent definition with tools |
| `agent/agent/prompts/system_prompt.py` | LLM instructions for A2UI output |
| `agent/agent/prompts/a2ui_examples.py` | Example A2UI JSON for LLM |

## Troubleshooting

### "Not Found" or JSON parse errors in the browser

Make sure the Python agent is running on port 10002. The Angular dev server proxies `/a2a` requests to the agent.

### Node.js version errors

The Angular CLI requires Node.js 20.19+ or 22.12+. Use nvm to switch:
```bash
nvm use 22
```

### Port already in use

If port 10002 is already in use:
```bash
lsof -ti:10002 | xargs kill -9
```

### Missing API key error

Make sure you've created `.env` in the agent folder with your Google API key:
```bash
cd agent
cp .env.example .env
# Edit .env and add: GOOGLE_API_KEY=your-key-here
```

### Angular build errors about InputSignal

This usually means a version mismatch. Clean and reinstall:
```bash
cd packages/angular-renderer
rm -rf node_modules dist
npm install && npm run build

cd ../../client
rm -rf node_modules .angular
npm install
```

## License

Apache 2.0 - See [LICENSE](../LICENSE) for details.
