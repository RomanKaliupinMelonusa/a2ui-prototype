# A2UI Angular Starter - Development Guide

> **Purpose**: This document provides everything a developer needs to understand and extend this A2UI Angular starter project.

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Backend Development (Agent)](#backend-development-agent)
5. [Frontend Development (Client)](#frontend-development-client)
6. [Transport Layer](#transport-layer)
7. [A2UI Message Flow](#a2ui-message-flow)
8. [Component Catalog](#component-catalog)
9. [Extending the Project](#extending-the-project)
10. [Quick Reference](#quick-reference)

---

## Overview

This is a self-contained Angular + Python starter project demonstrating the A2UI (Agent-to-UI) protocol. It shows how to build an AI-powered application where:

- **Agent (Backend)**: Python LLM agent generates structured UI responses
- **Client (Frontend)**: Angular app renders dynamic UI from agent responses

| Component | Technology | Location |
|-----------|------------|----------|
| **Agent** | Python 3.11+, Google ADK, LiteLLM | `agent/` |
| **Client** | Angular 21+, @a2ui/angular | `client/` |
| **Transport** | A2A JSON-RPC 2.0 Protocol | HTTP via proxy |
| **Renderer** | @a2ui/angular (built from packages) | `packages/` |

### Key Concepts

- **Surfaces**: UI regions controlled by the agent (rendered via `<a2ui-surface>`)
- **Components**: UI elements (Text, Button, Card, Column, Row, etc.)
- **Data Model**: Bound data that components reference via JSON Pointer paths
- **Actions**: User interactions that trigger events back to the agent

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT (Angular)                                │
│                                                                              │
│  ┌──────────────┐     ┌────────────────────────┐     ┌──────────────────┐  │
│  │    App       │────▶│   A2UIClient Service   │────▶│  MessageProcessor│  │
│  │  Component   │     │   (Transport Layer)    │     │   + <a2ui-surface>│  │
│  │              │◀────│                        │◀────│                  │  │
│  └──────────────┘     └────────────────────────┘     └──────────────────┘  │
│                               │                                              │
└───────────────────────────────│──────────────────────────────────────────────┘
                                │ HTTP (A2A JSON-RPC 2.0)
                                │ via proxy /a2a → localhost:10002
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              SERVER (Python)                                 │
│                                                                              │
│  ┌────────────────────────┐     ┌──────────────────┐     ┌──────────────┐  │
│  │   A2AStarletteApp      │────▶│ DemoAgentExecutor│────▶│  DemoAgent   │  │
│  │   (A2A Protocol)       │     │  (Parse/Route/   │     │  (LLM + ADK  │  │
│  │                        │◀────│   Format)        │◀────│   + Tools)   │  │
│  └────────────────────────┘     └──────────────────┘     └──────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
a2ui-angular-starter/
├── package.json                    # Root scripts (dev, client, agent)
├── README.md                       # Quick start guide
├── FRAMEWORK_GUIDE.md              # This file
│
├── agent/                          # Python Agent Backend
│   ├── pyproject.toml              # Python dependencies (uv)
│   └── agent/
│       ├── __main__.py             # Server entry point
│       ├── agent.py                # LLM agent (Google ADK + LiteLLM)
│       ├── agent_executor.py       # A2A request/response handler
│       ├── tools/
│       │   └── demo_tools.py       # Tools the LLM can call
│       └── prompts/
│           ├── system_prompt.py    # LLM instruction prompts
│           └── a2ui_examples.py    # A2UI JSON examples for LLM
│
├── client/                         # Angular Client Frontend
│   ├── package.json                # Client dependencies
│   ├── proxy.conf.json             # Dev server proxy config
│   ├── angular.json                # Angular CLI configuration
│   └── src/
│       ├── main.ts                 # Bootstrap entry point
│       ├── index.html              # HTML template
│       └── app/
│           ├── app.ts              # Root component
│           ├── app.html            # Root template
│           ├── app.config.ts       # Angular + A2UI configuration
│           └── core/
│               └── services/
│                   └── a2ui-client.service.ts  # Transport layer
│           └── a2ui/
│               ├── catalog/        # Custom component extensions
│               └── theme/          # Visual styling configuration
│
└── packages/                       # Local A2UI Libraries
    ├── lit-core/                   # @a2ui/lit - Core types & utilities
    ├── angular-renderer/           # @a2ui/angular - Angular components
    └── a2ui-agent/                 # Python A2UI extension utilities
```

---

## Backend Development (Agent)

### 1. Entry Point (`agent/__main__.py`)

The entry point creates the A2A server:

```python
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2ui.extension.a2ui_extension import get_a2ui_agent_extension

def main(host: str = "0.0.0.0", port: int = 10002):
    # 1. Define capabilities with A2UI extension
    capabilities = AgentCapabilities(
        streaming=True,
        extensions=[get_a2ui_agent_extension()],  # Declares A2UI support
    )

    # 2. Define agent skills
    skill = AgentSkill(
        id="demo_agent",
        name="A2UI Demo Agent",
        description="Explains A2UI and generates interactive UI responses",
        tags=["a2ui", "demo"],
        examples=["What is A2UI?", "Show me A2UI components"],
    )

    # 3. Create agent card (discovery document)
    agent_card = AgentCard(
        name="A2UI Demo Agent",
        description="A demo agent that explains A2UI protocol",
        url=f"http://{host}:{port}",
        version="1.0.0",
        capabilities=capabilities,
        skills=[skill],
    )

    # 4. Create executor and handler
    agent_executor = DemoAgentExecutor(base_url=f"http://{host}:{port}")
    request_handler = DefaultRequestHandler(
        agent_executor=agent_executor,
        task_store=InMemoryTaskStore(),
    )

    # 5. Build and run server
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )
    app = server.build()

    # 6. Add CORS middleware for browser access
    app.add_middleware(CORSMiddleware, ...)

    uvicorn.run(app, host=host, port=port)
```

### 2. Agent Executor (`agent/agent_executor.py`)

The executor bridges A2A protocol with the LLM agent:

```python
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import DataPart, Part, TaskState, TextPart
from a2ui.extension.a2ui_extension import create_a2ui_part, try_activate_a2ui_extension

class DemoAgentExecutor(AgentExecutor):
    def __init__(self, base_url: str):
        # Maintain two agents: UI and text-only
        self.ui_agent = DemoAgent(base_url=base_url, use_ui=True)
        self.text_agent = DemoAgent(base_url=base_url, use_ui=False)

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        # 1. Check if client supports A2UI
        use_ui = try_activate_a2ui_extension(context)
        agent = self.ui_agent if use_ui else self.text_agent

        # 2. Parse message parts for text or UI events
        query = ""
        ui_event_part = None

        for part in context.message.parts:
            if isinstance(part.root, DataPart):
                if "userAction" in part.root.data:
                    ui_event_part = part.root.data["userAction"]
            elif isinstance(part.root, TextPart):
                query = part.root.text

        # 3. Handle UI events (button clicks, etc.)
        if ui_event_part:
            action = ui_event_part.get("name")
            ctx = ui_event_part.get("context", {})
            query = f"User triggered action: {action} with context: {ctx}"
        else:
            query = context.get_user_input()

        # 4. Stream agent response
        async for item in agent.stream(query, task.context_id):
            if item["is_task_complete"]:
                content = item["content"]
                final_parts = self._parse_response(content, use_ui)
                await updater.update_status(TaskState.input_required, ...)

    def _parse_response(self, content: str, use_ui: bool) -> list[Part]:
        """Parse LLM output into A2A message parts."""
        if "---a2ui_JSON---" in content:
            text_content, json_string = content.split("---a2ui_JSON---", 1)
            json_data = json.loads(json_string.strip())
            return [create_a2ui_part(msg) for msg in json_data]
        return [Part(root=TextPart(text=content))]
```

### 3. LLM Agent (`agent/agent.py`)

The agent uses Google ADK with LiteLLM for multi-provider support:

```python
from google.adk.agents.llm_agent import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner

class DemoAgent:
    def __init__(self, base_url: str, use_ui: bool = False):
        self.use_ui = use_ui
        self._agent = self._build_agent()
        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService(),
        )

    def _build_agent(self) -> LlmAgent:
        model_name = os.getenv("LITELLM_MODEL", "gemini/gemini-2.5-flash")
        instruction = get_ui_prompt() if self.use_ui else get_text_prompt()

        return LlmAgent(
            model=LiteLlm(model=model_name),
            name="a2ui_demo_agent",
            description="Demo agent for A2UI",
            instruction=instruction,
            tools=[get_demo_info, get_component_catalog],
        )

    async def stream(self, query: str, session_id: str):
        # Stream LLM responses
        async for event in self._runner.run_async(...):
            if event.is_final_response():
                yield {"is_task_complete": True, "content": event.content.parts[0].text}
            else:
                yield {"is_task_complete": False, "updates": "Processing..."}
```

### 4. Agent Tools (`agent/tools/demo_tools.py`)

Tools provide information the LLM uses to generate responses:

```python
from google.adk.tools.tool_context import ToolContext

def get_demo_info(topic: str, tool_context: ToolContext) -> str:
    """
    Get information about A2UI concepts.

    Args:
        topic: The topic (e.g., "A2UI", "components", "data binding")
        tool_context: ADK context (automatically injected)

    Returns:
        JSON string with topic information
    """
    topics = {
        "a2ui": {"title": "A2UI Protocol", "description": "..."},
        "components": {"title": "Component Catalog", "components": [...]},
        # ...
    }
    return json.dumps(topics.get(topic.lower(), {"error": "Unknown topic"}))

def get_component_catalog(tool_context: ToolContext) -> str:
    """Get the complete A2UI component catalog."""
    return json.dumps({
        "layout": ["Column", "Row", "Card", "Container"],
        "display": ["Text", "Image", "Icon", "Divider"],
        "interactive": ["Button", "TextField", "Switch"],
    })
```

### 5. System Prompt (`agent/prompts/system_prompt.py`)

The prompt instructs the LLM on how to generate A2UI responses:

```python
def get_ui_prompt() -> str:
    return f"""
You are a helpful demo agent that generates A2UI responses.

## Response Format
Your response MUST be in two parts, separated by: `---a2ui_JSON---`

**Part 1**: A brief conversational message (1-2 sentences)
**Part 2**: A raw JSON array of A2UI messages (no markdown code fences!)

Example:
```
Here's the information!
---a2ui_JSON---
[{{"beginRendering": ...}}, {{"surfaceUpdate": ...}}, {{"dataModelUpdate": ...}}]
```

## A2UI Message Types
1. `beginRendering`: Initialize surface with root component
2. `surfaceUpdate`: Define the component tree
3. `dataModelUpdate`: Populate data values

{A2UI_EXAMPLES}
"""
```

---

## Frontend Development (Client)

### 1. App Configuration (`client/src/app/app.config.ts`)

Configure Angular with A2UI support:

```typescript
import { ApplicationConfig, provideZonelessChangeDetection } from '@angular/core';
import { Catalog, DEFAULT_CATALOG, provideA2UI } from '@a2ui/angular';
import { theme } from './a2ui/theme/theme';
import { extendedCatalog } from './a2ui/catalog';

export const appConfig: ApplicationConfig = {
  providers: [
    // Modern signal-based change detection
    provideZonelessChangeDetection(),

    // Configure A2UI with catalog and theme
    provideA2UI({
      catalog: { ...DEFAULT_CATALOG, ...extendedCatalog } as Catalog,
      theme: theme,
    }),
  ],
};
```

### 2. Root Component (`client/src/app/app.ts`)

The main app component orchestrates the demo flow:

```typescript
import { Component, inject, signal } from '@angular/core';
import { MessageProcessor, Surface } from '@a2ui/angular';
import { A2UIClient } from './core/services/a2ui-client.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  imports: [Surface],
})
export class App {
  protected client = inject(A2UIClient);
  protected processor = inject(MessageProcessor);
  protected hasData = signal(false);

  protected async handleSubmit(event: SubmitEvent) {
    event.preventDefault();
    const form = event.target as HTMLFormElement;
    const query = new FormData(form).get('query') as string;

    if (query?.trim()) {
      await this.client.sendMessage(query);
      this.hasData.set(true);
    }
  }
}
```

### 3. App Template (`client/src/app/app.html`)

Render surfaces dynamically:

```html
@if (!hasData()) {
  <form (submit)="handleSubmit($event)">
    <input name="query" placeholder="Ask about A2UI..." />
    <button type="submit">Send</button>
  </form>
} @else {
  @for (surface of processor.getSurfaces() | keyvalue; track surface.key) {
    <a2ui-surface [surfaceId]="surface.key" [surface]="surface.value" />
  }
}
```

### 4. Transport Service (`client/src/app/core/services/a2ui-client.service.ts`)

The A2UIClient service handles communication with the agent:

```typescript
import { inject, Injectable, signal } from '@angular/core';
import { MessageProcessor, DispatchedEvent } from '@a2ui/angular';
import { Types } from '@a2ui/lit/0.8';

interface A2ARequest {
  jsonrpc: '2.0';
  method: string;
  id: string;
  params: {
    message: {
      messageId: string;
      role: 'user';
      parts: Array<{ kind: 'text'; text: string } | { kind: 'data'; data: unknown }>;
      extensions?: string[];
    };
  };
}

@Injectable({ providedIn: 'root' })
export class A2UIClient {
  private processor = inject(MessageProcessor);
  readonly isLoading = signal(false);
  private requestId = 0;

  constructor() {
    // Subscribe to UI action events (button clicks, etc.)
    this.processor.events.subscribe(async (event: DispatchedEvent) => {
      const messages = await this.sendMessage(event.message);
      event.completion.next(messages);
      event.completion.complete();
    });
  }

  async sendMessage(request: Types.A2UIClientEventMessage | string): Promise<Types.ServerToClientMessage[]> {
    this.isLoading.set(true);
    try {
      const response = await this.sendToAgent(request);
      this.processor.clearSurfaces();
      this.processor.processMessages(response);
      return response;
    } finally {
      this.isLoading.set(false);
    }
  }

  private async sendToAgent(message: Types.A2UIClientEventMessage | string): Promise<Types.ServerToClientMessage[]> {
    const requestId = String(++this.requestId);
    const messageId = `msg-${Date.now()}-${requestId}`;

    const parts = typeof message === 'string'
      ? [{ kind: 'text', text: message }]
      : [{ kind: 'data', data: message }];

    const request: A2ARequest = {
      jsonrpc: '2.0',
      method: 'message/send',
      id: requestId,
      params: {
        message: {
          messageId,
          role: 'user',
          parts,
          extensions: ['https://a2ui.org/a2a-extension/a2ui/v0.8'],
        },
      },
    };

    const response = await fetch('/a2a', {
      body: JSON.stringify(request),
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });

    const data = await response.json();
    // Extract A2UI messages from response parts...
    return messages;
  }
}
```

---

## Transport Layer

### Proxy Configuration (`client/proxy.conf.json`)

The Angular dev server proxies `/a2a` to the Python agent:

```json
{
  "/a2a": {
    "target": "http://localhost:10002",
    "secure": false,
    "changeOrigin": true,
    "pathRewrite": { "^/a2a": "/" }
  }
}
```

### A2A JSON-RPC 2.0 Protocol

The transport uses A2A's JSON-RPC 2.0 format:

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "message/send",
  "id": "1",
  "params": {
    "message": {
      "messageId": "msg-123",
      "role": "user",
      "parts": [{ "kind": "text", "text": "What is A2UI?" }],
      "extensions": ["https://a2ui.org/a2a-extension/a2ui/v0.8"]
    }
  }
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "id": "1",
  "result": {
    "kind": "task",
    "status": {
      "message": {
        "parts": [
          { "kind": "text", "text": "Here's information about A2UI!" },
          { "kind": "data", "data": { "beginRendering": {...} } },
          { "kind": "data", "data": { "surfaceUpdate": {...} } },
          { "kind": "data", "data": { "dataModelUpdate": {...} } }
        ]
      }
    }
  }
}
```

---

## A2UI Message Flow

### Complete Request/Response Cycle

```
1. User types "What is A2UI?" and clicks Send

2. Client (A2UIClient.sendMessage):
   └─ Builds JSON-RPC request with A2UI extension header
   └─ POST /a2a → proxy → localhost:10002

3. Server (A2AStarletteApp):
   └─ Routes to DefaultRequestHandler
   └─ Calls DemoAgentExecutor.execute()

4. Executor:
   └─ Checks A2UI extension support
   └─ Extracts query from TextPart
   └─ Calls agent.stream(query)

5. Agent (DemoAgent):
   └─ Sends query to LLM with system prompt
   └─ LLM calls get_demo_info("a2ui") tool
   └─ LLM generates response with A2UI JSON
   └─ Yields {"is_task_complete": True, "content": "...---a2ui_JSON---[...]"}

6. Executor:
   └─ Parses response at "---a2ui_JSON---" delimiter
   └─ Creates A2UI message parts using create_a2ui_part()
   └─ Returns via event_queue

7. Client (response handling):
   └─ Extracts A2UI messages from response parts
   └─ Calls processor.clearSurfaces()
   └─ Calls processor.processMessages(messages)

8. Renderer (MessageProcessor + Surface):
   └─ Processes beginRendering → creates surface
   └─ Processes surfaceUpdate → builds component tree
   └─ Processes dataModelUpdate → populates data
   └─ Angular renders <a2ui-surface> with components
```

### A2UI Message Types

| Message | Purpose | When Used |
|---------|---------|-----------|
| `beginRendering` | Create/initialize a surface | First message for new UI |
| `surfaceUpdate` | Define component tree | After beginRendering |
| `dataModelUpdate` | Set data values | When components use data binding |
| `endRendering` | Close a surface | Optional cleanup |

---

## Component Catalog

### Layout Components

| Component | Description | Example |
|-----------|-------------|---------|
| `Column` | Vertical layout | `{"Column": {"children": {"explicitList": ["a", "b"]}}}` |
| `Row` | Horizontal layout | `{"Row": {"children": {"explicitList": ["a", "b"]}}}` |
| `Card` | Container with styling | `{"Card": {"child": "content"}}` |
| `Container` | Generic wrapper | `{"Container": {"child": "content"}}` |

### Display Components

| Component | Description | Example |
|-----------|-------------|---------|
| `Text` | Text display | `{"Text": {"text": {"literalString": "Hello"}, "usageHint": "h1"}}` |
| `Image` | Image display | `{"Image": {"url": {"literalString": "http://..."}}}` |
| `Icon` | Material icon | `{"Icon": {"name": {"literalString": "check"}}}` |
| `Divider` | Separator line | `{"Divider": {}}` |

### Interactive Components

| Component | Description | Example |
|-----------|-------------|---------|
| `Button` | Clickable button | `{"Button": {"child": "label", "primary": true, "action": {...}}}` |
| `TextField` | Text input | `{"TextField": {"label": {"literalString": "Name"}}}` |

### Data Binding

Components can use literal values or path references:

```json
// Literal value
{"text": {"literalString": "Static Text"}}

// Path reference (resolved from data model)
{"text": {"path": "/title"}}
```

Data model example:
```json
{
  "dataModelUpdate": {
    "surfaceId": "my-surface",
    "path": "/",
    "contents": [
      {"key": "title", "valueString": "Dynamic Title"},
      {"key": "items", "valueMap": [
        {"key": "0", "valueMap": [{"key": "name", "valueString": "Item 1"}]}
      ]}
    ]
  }
}
```

---

## Extending the Project

### Adding a Custom Tool

1. Create tool function in `agent/agent/tools/demo_tools.py`:

```python
def my_custom_tool(param: str, tool_context: ToolContext) -> str:
    """Tool description for LLM."""
    # Your logic here
    return json.dumps({"result": "..."})
```

2. Register in `agent/agent/agent.py`:

```python
return LlmAgent(
    ...
    tools=[get_demo_info, get_component_catalog, my_custom_tool],
)
```

### Adding a Custom Angular Component

1. Create component in `client/src/app/a2ui/catalog/`:

```typescript
import { Component } from '@angular/core';
import { DynamicComponent } from '@a2ui/angular';

@Component({
  selector: 'custom-chart',
  template: `<div>Chart: {{ componentSpec | json }}</div>`,
})
export class CustomChart extends DynamicComponent {}
```

2. Register in catalog:

```typescript
// client/src/app/a2ui/catalog/index.ts
export const extendedCatalog: Partial<Catalog> = {
  Chart: () => CustomChart,
};
```

### Modifying the Theme

Edit `client/src/app/a2ui/theme/theme.ts`:

```typescript
export const theme: Theme = {
  button: {
    base: 'custom-button-class',
    primary: 'custom-primary-class',
    // ...
  },
  card: {
    base: 'custom-card-class',
    // ...
  },
  // ...
};
```

---

## Quick Reference

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LITELLM_MODEL` | `gemini/gemini-2.5-flash` | LLM model to use |
| `GEMINI_API_KEY` | (required) | API key for Gemini models |
| `OPENAI_API_KEY` | (optional) | API key for OpenAI models |
| `ANTHROPIC_API_KEY` | (optional) | API key for Anthropic models |

### Running the Project

```bash
# Terminal 1 - Agent
cd agent
export GEMINI_API_KEY="your-key"
uv run python -m agent

# Terminal 2 - Client
cd client
nvm use 22
npm start
```

### Key Files to Modify

| Task | File |
|------|------|
| Change LLM behavior | `agent/agent/prompts/system_prompt.py` |
| Add agent tools | `agent/agent/tools/demo_tools.py` |
| Handle new actions | `agent/agent/agent_executor.py` |
| Add Angular components | `client/src/app/a2ui/catalog/` |
| Change styling | `client/src/app/a2ui/theme/theme.ts` |
| Modify transport | `client/src/app/core/services/a2ui-client.service.ts` |

### Common Patterns

**Button with Action:**
```json
{
  "Button": {
    "child": "button-label",
    "primary": true,
    "action": {
      "name": "my_action",
      "context": [
        {"key": "itemId", "value": {"path": "/selectedId"}}
      ]
    }
  }
}
```

**List with Template:**
```json
{
  "List": {
    "direction": "vertical",
    "children": {
      "template": {
        "componentId": "item-template",
        "dataBinding": "/items"
      }
    }
  }
}
```

**Conditional Text:**
```json
{
  "Text": {
    "text": {"path": "/message"},
    "usageHint": "body"
  }
}
```
