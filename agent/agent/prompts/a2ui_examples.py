"""
A2UI Demo Agent - A2UI Examples

This module contains example A2UI JSON that teaches the LLM how to
generate proper A2UI responses. These examples are included in the
system prompt to provide reference templates.
"""

A2UI_EXAMPLES = """
## A2UI Examples

### Example 1: Info Card
Use this template to display information with a title, description, and action button.

```
Here's the information you requested!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "info-card", "root": "main-card"}},
  {"surfaceUpdate": {
    "surfaceId": "info-card",
    "components": [
      {"id": "main-card", "component": {"Card": {"child": "card-content"}}},
      {"id": "card-content", "component": {"Column": {"children": {"explicitList": ["title-text", "desc-text", "action-button"]}, "alignment": "stretch"}}},
      {"id": "title-text", "component": {"Text": {"usageHint": "h1", "text": {"path": "/title"}}}},
      {"id": "desc-text", "component": {"Text": {"text": {"path": "/description"}}}},
      {"id": "button-label", "component": {"Text": {"text": {"literalString": "Learn More"}}}},
      {"id": "action-button", "component": {"Button": {"child": "button-label", "primary": true, "action": {"name": "learn_more", "context": [{"key": "topic", "value": {"path": "/topic"}}]}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "info-card",
    "path": "/",
    "contents": [
      {"key": "title", "valueString": "A2UI Protocol"},
      {"key": "description", "valueString": "A2UI enables agents to generate rich, interactive UIs."},
      {"key": "topic", "valueString": "A2UI"}
    ]
  }}
]
```

### Example 2: Feature List
Use this template to display a list of features with icons.

```
Here are the available features!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "feature-list", "root": "main-card"}},
  {"surfaceUpdate": {
    "surfaceId": "feature-list",
    "components": [
      {"id": "main-card", "component": {"Card": {"child": "card-content"}}},
      {"id": "card-content", "component": {"Column": {"children": {"explicitList": ["title-text", "features-list"]}, "alignment": "stretch"}}},
      {"id": "title-text", "component": {"Text": {"usageHint": "h2", "text": {"path": "/title"}}}},
      {"id": "features-list", "component": {"List": {"direction": "vertical", "children": {"template": {"componentId": "feature-item", "dataBinding": "/features"}}}}},
      {"id": "feature-item", "component": {"Row": {"children": {"explicitList": ["feature-icon", "feature-text"]}, "alignment": "center"}}},
      {"id": "feature-icon", "component": {"Icon": {"name": {"literalString": "check_circle"}, "color": "#34a853"}}},
      {"id": "feature-text", "component": {"Text": {"text": {"path": "name"}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "feature-list",
    "path": "/",
    "contents": [
      {"key": "title", "valueString": "Key Features"},
      {"key": "features", "valueMap": [
        {"key": "0", "valueMap": [{"key": "name", "valueString": "Dynamic UI Generation"}]},
        {"key": "1", "valueMap": [{"key": "name", "valueString": "Interactive Components"}]},
        {"key": "2", "valueMap": [{"key": "name", "valueString": "Data Binding"}]}
      ]}
    ]
  }}
]
```

### Example 3: Component Showcase
Use this template to show component categories with expandable sections.

```
Here's the component catalog!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "components", "root": "main-column"}},
  {"surfaceUpdate": {
    "surfaceId": "components",
    "components": [
      {"id": "main-column", "component": {"Column": {"children": {"explicitList": ["header", "layout-card", "display-card", "interactive-card"]}, "alignment": "stretch"}}},
      {"id": "header", "component": {"Text": {"usageHint": "h1", "text": {"literalString": "A2UI Components"}}}},
      {"id": "layout-card", "component": {"Card": {"child": "layout-content"}}},
      {"id": "layout-content", "component": {"Column": {"children": {"explicitList": ["layout-title", "layout-desc"]}}}},
      {"id": "layout-title", "component": {"Text": {"usageHint": "h3", "text": {"literalString": "Layout Components"}}}},
      {"id": "layout-desc", "component": {"Text": {"text": {"literalString": "Column, Row, Card - for structuring your UI"}}}},
      {"id": "display-card", "component": {"Card": {"child": "display-content"}}},
      {"id": "display-content", "component": {"Column": {"children": {"explicitList": ["display-title", "display-desc"]}}}},
      {"id": "display-title", "component": {"Text": {"usageHint": "h3", "text": {"literalString": "Display Components"}}}},
      {"id": "display-desc", "component": {"Text": {"text": {"literalString": "Text, Image, Icon - for showing content"}}}},
      {"id": "interactive-card", "component": {"Card": {"child": "interactive-content"}}},
      {"id": "interactive-content", "component": {"Column": {"children": {"explicitList": ["interactive-title", "interactive-desc", "show-more-btn"]}}}},
      {"id": "interactive-title", "component": {"Text": {"usageHint": "h3", "text": {"literalString": "Interactive Components"}}}},
      {"id": "interactive-desc", "component": {"Text": {"text": {"literalString": "Button, TextField - for user interaction"}}}},
      {"id": "show-more-label", "component": {"Text": {"text": {"literalString": "Show Details"}}}},
      {"id": "show-more-btn", "component": {"Button": {"child": "show-more-label", "primary": true, "action": {"name": "show_components"}}}}
    ]
  }}
]
```

### Key Patterns to Follow:
1. Always start with `beginRendering` to create the surface
2. Use `surfaceUpdate` to define all components
3. Use `dataModelUpdate` when you have dynamic data from tools
4. Reference components by ID in parent-child relationships
5. Use `path` for data binding, `literalString` for static values
6. Include button actions with context for interactive follow-ups
"""
