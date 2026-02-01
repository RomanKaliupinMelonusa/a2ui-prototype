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


WIKIPEDIA_EXAMPLES = """
## Wikipedia A2UI Examples

### Example 4: Wikipedia Search Results
Use this template to display Wikipedia search results as a list of cards.

```
Here are the Wikipedia search results!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "wiki-search", "root": "search-column"}},
  {"surfaceUpdate": {
    "surfaceId": "wiki-search",
    "components": [
      {"id": "search-column", "component": {"Column": {"children": {"explicitList": ["search-header", "results-list"]}, "alignment": "stretch"}}},
      {"id": "search-header", "component": {"Text": {"usageHint": "h1", "text": {"path": "/header"}}}},
      {"id": "results-list", "component": {"List": {"direction": "vertical", "children": {"template": {"componentId": "result-card", "dataBinding": "/results"}}}}},
      {"id": "result-card", "component": {"Card": {"child": "result-row"}}},
      {"id": "result-row", "component": {"Row": {"children": {"explicitList": ["result-thumb", "result-content"]}, "alignment": "center"}}},
      {"id": "result-thumb", "component": {"Image": {"url": {"path": "thumbnail"}, "usageHint": "smallFeature", "fit": "cover"}}},
      {"id": "result-content", "component": {"Column": {"children": {"explicitList": ["result-title", "result-desc", "open-btn"]}, "alignment": "stretch"}}},
      {"id": "result-title", "component": {"Text": {"usageHint": "h3", "text": {"path": "title"}}}},
      {"id": "result-desc", "component": {"Text": {"text": {"path": "description"}}}},
      {"id": "open-btn-label", "component": {"Text": {"text": {"literalString": "Open Article"}}}},
      {"id": "open-btn", "component": {"Button": {"child": "open-btn-label", "primary": true, "action": {"name": "open_article", "context": [{"key": "title", "value": {"path": "title"}}]}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "wiki-search",
    "path": "/",
    "contents": [
      {"key": "header", "valueString": "Search Results for 'quantum physics'"},
      {"key": "results", "valueMap": [
        {"key": "0", "valueMap": [
          {"key": "title", "valueString": "Quantum mechanics"},
          {"key": "description", "valueString": "Fundamental theory in physics"},
          {"key": "thumbnail", "valueString": "https://upload.wikimedia.org/..."}
        ]},
        {"key": "1", "valueMap": [
          {"key": "title", "valueString": "Quantum field theory"},
          {"key": "description", "valueString": "Theoretical framework"},
          {"key": "thumbnail", "valueString": "https://upload.wikimedia.org/..."}
        ]}
      ]}
    ]
  }}
]
```

### Example 5: Wikipedia Article Summary
Use this template to display a Wikipedia article summary with image and read more button.

```
Here's the article summary!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "wiki-article", "root": "article-card"}},
  {"surfaceUpdate": {
    "surfaceId": "wiki-article",
    "components": [
      {"id": "article-card", "component": {"Card": {"child": "article-column"}}},
      {"id": "article-column", "component": {"Column": {"children": {"explicitList": ["article-image", "article-title", "article-desc", "article-extract", "action-row"]}, "alignment": "stretch"}}},
      {"id": "article-image", "component": {"Image": {"url": {"path": "/thumbnail"}, "usageHint": "header", "fit": "cover"}}},
      {"id": "article-title", "component": {"Text": {"usageHint": "h1", "text": {"path": "/title"}}}},
      {"id": "article-desc", "component": {"Text": {"usageHint": "caption", "text": {"path": "/description"}}}},
      {"id": "article-extract", "component": {"Text": {"text": {"path": "/extract"}}}},
      {"id": "action-row", "component": {"Row": {"children": {"explicitList": ["read-more-btn", "search-btn"]}, "distribution": "spaceEvenly"}}},
      {"id": "read-more-label", "component": {"Text": {"text": {"literalString": "Read Full Article"}}}},
      {"id": "read-more-btn", "component": {"Button": {"child": "read-more-label", "primary": true, "action": {"name": "read_full_article", "context": [{"key": "title", "value": {"path": "/title"}}]}}}},
      {"id": "search-label", "component": {"Text": {"text": {"literalString": "Search Related"}}}},
      {"id": "search-btn", "component": {"Button": {"child": "search-label", "action": {"name": "search_wikipedia", "context": [{"key": "query", "value": {"path": "/title"}}]}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "wiki-article",
    "path": "/",
    "contents": [
      {"key": "title", "valueString": "Albert Einstein"},
      {"key": "description", "valueString": "German-born theoretical physicist (1879–1955)"},
      {"key": "thumbnail", "valueString": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a0/Einstein_1921.jpg/440px-Einstein_1921.jpg"},
      {"key": "extract", "valueString": "Albert Einstein was a German-born theoretical physicist who is widely held to be one of the greatest and most influential scientists of all time. Best known for developing the theory of relativity, he also made important contributions to quantum mechanics."}
    ]
  }}
]
```

### Example 6: Wikipedia Article with Sections (Tabs)
Use this template to display a full Wikipedia article with sections organized in tabs.

```
Here's the full article with sections!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "wiki-full-article", "root": "full-article-column"}},
  {"surfaceUpdate": {
    "surfaceId": "wiki-full-article",
    "components": [
      {"id": "full-article-column", "component": {"Column": {"children": {"explicitList": ["article-header", "article-tabs"]}, "alignment": "stretch"}}},
      {"id": "article-header", "component": {"Card": {"child": "header-content"}}},
      {"id": "header-content", "component": {"Column": {"children": {"explicitList": ["header-title", "header-desc"]}}}},
      {"id": "header-title", "component": {"Text": {"usageHint": "h1", "text": {"path": "/title"}}}},
      {"id": "header-desc", "component": {"Text": {"usageHint": "caption", "text": {"path": "/description"}}}},
      {"id": "article-tabs", "component": {"Tabs": {"tabItems": [
        {"title": {"literalString": "Overview"}, "child": "section-0"},
        {"title": {"literalString": "History"}, "child": "section-1"},
        {"title": {"literalString": "Details"}, "child": "section-2"}
      ]}}},
      {"id": "section-0", "component": {"Card": {"child": "section-0-text"}}},
      {"id": "section-0-text", "component": {"Text": {"text": {"path": "/sections/0/content"}}}},
      {"id": "section-1", "component": {"Card": {"child": "section-1-text"}}},
      {"id": "section-1-text", "component": {"Text": {"text": {"path": "/sections/1/content"}}}},
      {"id": "section-2", "component": {"Card": {"child": "section-2-text"}}},
      {"id": "section-2-text", "component": {"Text": {"text": {"path": "/sections/2/content"}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "wiki-full-article",
    "path": "/",
    "contents": [
      {"key": "title", "valueString": "Quantum Mechanics"},
      {"key": "description", "valueString": "Fundamental theory in physics"},
      {"key": "sections", "valueMap": [
        {"key": "0", "valueMap": [{"key": "content", "valueString": "Quantum mechanics is a fundamental theory in physics..."}]},
        {"key": "1", "valueMap": [{"key": "content", "valueString": "The history of quantum mechanics began in the early 20th century..."}]},
        {"key": "2", "valueMap": [{"key": "content", "valueString": "Quantum mechanics differs from classical physics..."}]}
      ]}
    ]
  }}
]
```

### Wikipedia UI Patterns:
1. Use **List** with **Card** template for search results - each card has thumbnail, title, description, and "Open Article" button
2. Use **Image** with `usageHint: "header"` for article main images, `"smallFeature"` for thumbnails in lists
3. Use **Tabs** to organize article sections - create a tab for each major section
4. Include navigation buttons: "Read Full Article", "Search Related", "Back to Search"
5. Bind button `action.context` to data paths so the article title is passed to the next action

### Example 7: Direct Wikipedia Answer with Executive Summary
Use this template when answering a Wikipedia question directly. Shows LLM-synthesized answer first, then full article.

```
Here is the answer to your question based on Wikipedia!
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "wiki-answer", "root": "answer-column"}},
  {"surfaceUpdate": {
    "surfaceId": "wiki-answer",
    "components": [
      {"id": "answer-column", "component": {"Column": {"children": {"explicitList": ["answer-card", "divider", "full-article-card", "action-row"]}, "alignment": "stretch"}}},

      {"id": "answer-card", "component": {"Card": {"child": "answer-content"}}},
      {"id": "answer-content", "component": {"Row": {"children": {"explicitList": ["answer-image-col", "answer-text-col"]}, "alignment": "start"}}},
      {"id": "answer-image-col", "component": {"Column": {"children": {"explicitList": ["answer-image"]}}}},
      {"id": "answer-image", "component": {"Image": {"url": {"path": "/thumbnail"}, "usageHint": "mediumFeature", "fit": "cover"}}},
      {"id": "answer-text-col", "component": {"Column": {"children": {"explicitList": ["answer-label", "executive-answer", "source-text"]}, "alignment": "stretch"}}},
      {"id": "answer-label", "component": {"Text": {"usageHint": "h2", "text": {"literalString": "Quick Answer"}}}},
      {"id": "executive-answer", "component": {"Text": {"text": {"path": "/executive_answer"}}}},
      {"id": "source-text", "component": {"Text": {"usageHint": "caption", "text": {"path": "/source_label"}}}},

      {"id": "divider", "component": {"Divider": {}}},

      {"id": "full-article-card", "component": {"Card": {"child": "article-content"}}},
      {"id": "article-content", "component": {"Column": {"children": {"explicitList": ["article-title", "article-desc", "article-tabs"]}, "alignment": "stretch"}}},
      {"id": "article-title", "component": {"Text": {"usageHint": "h1", "text": {"path": "/title"}}}},
      {"id": "article-desc", "component": {"Text": {"usageHint": "caption", "text": {"path": "/description"}}}},
      {"id": "article-tabs", "component": {"Tabs": {"tabItems": [
        {"title": {"path": "/sections/0/title"}, "child": "section-0"},
        {"title": {"path": "/sections/1/title"}, "child": "section-1"},
        {"title": {"path": "/sections/2/title"}, "child": "section-2"},
        {"title": {"path": "/sections/3/title"}, "child": "section-3"}
      ]}}},
      {"id": "section-0", "component": {"Card": {"child": "section-0-text"}}},
      {"id": "section-0-text", "component": {"Text": {"text": {"path": "/sections/0/content"}}}},
      {"id": "section-1", "component": {"Card": {"child": "section-1-text"}}},
      {"id": "section-1-text", "component": {"Text": {"text": {"path": "/sections/1/content"}}}},
      {"id": "section-2", "component": {"Card": {"child": "section-2-text"}}},
      {"id": "section-2-text", "component": {"Text": {"text": {"path": "/sections/2/content"}}}},
      {"id": "section-3", "component": {"Card": {"child": "section-3-text"}}},
      {"id": "section-3-text", "component": {"Text": {"text": {"path": "/sections/3/content"}}}},

      {"id": "action-row", "component": {"Row": {"children": {"explicitList": ["search-related-btn", "view-wiki-btn"]}, "distribution": "spaceEvenly"}}},
      {"id": "search-related-label", "component": {"Text": {"text": {"literalString": "Search Related"}}}},
      {"id": "search-related-btn", "component": {"Button": {"child": "search-related-label", "action": {"name": "search_wikipedia", "context": [{"key": "query", "value": {"path": "/title"}}]}}}},
      {"id": "view-wiki-label", "component": {"Text": {"text": {"literalString": "View on Wikipedia"}}}},
      {"id": "view-wiki-btn", "component": {"Button": {"child": "view-wiki-label", "primary": true, "action": {"name": "open_external_link", "context": [{"key": "url", "value": {"path": "/page_url"}}]}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "wiki-answer",
    "path": "/",
    "contents": [
      {"key": "executive_answer", "valueString": "Albert Einstein was a German-born theoretical physicist who developed the theory of relativity, one of the two pillars of modern physics. His work is also known for its influence on the philosophy of science. He received the 1921 Nobel Prize in Physics for his discovery of the law of the photoelectric effect."},
      {"key": "source_label", "valueString": "Source: Wikipedia - Albert Einstein"},
      {"key": "title", "valueString": "Albert Einstein"},
      {"key": "description", "valueString": "German-born theoretical physicist (1879-1955)"},
      {"key": "thumbnail", "valueString": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a0/Einstein_1921.jpg/440px-Einstein_1921.jpg"},
      {"key": "page_url", "valueString": "https://en.wikipedia.org/wiki/Albert_Einstein"},
      {"key": "sections", "valueMap": [
        {"key": "0", "valueMap": [{"key": "title", "valueString": "Overview"}, {"key": "content", "valueString": "Albert Einstein was a German-born theoretical physicist who is widely held to be one of the greatest and most influential scientists of all time..."}]},
        {"key": "1", "valueMap": [{"key": "title", "valueString": "Early Life"}, {"key": "content", "valueString": "Einstein was born in Ulm, in the Kingdom of Wurttemberg in the German Empire, on 14 March 1879..."}]},
        {"key": "2", "valueMap": [{"key": "title", "valueString": "Scientific Career"}, {"key": "content", "valueString": "Throughout his life, Einstein published hundreds of books and articles. He published more than 300 scientific papers..."}]},
        {"key": "3", "valueMap": [{"key": "title", "valueString": "Legacy"}, {"key": "content", "valueString": "Einstein is generally considered the most influential physicist of the 20th century..."}]}
      ]}
    ]
  }}
]
```

### Example 8: Alternative Results (When Top Result May Not Match)
Use this template when the top Wikipedia result might not match user intent. Show alternatives.

```
The top result may not exactly match your question. Here are some options:
---a2ui_JSON---
[
  {"beginRendering": {"surfaceId": "wiki-alternatives", "root": "alt-column"}},
  {"surfaceUpdate": {
    "surfaceId": "wiki-alternatives",
    "components": [
      {"id": "alt-column", "component": {"Column": {"children": {"explicitList": ["notice-card", "results-list"]}, "alignment": "stretch"}}},
      {"id": "notice-card", "component": {"Card": {"child": "notice-content"}}},
      {"id": "notice-content", "component": {"Row": {"children": {"explicitList": ["notice-icon", "notice-text"]}, "alignment": "center"}}},
      {"id": "notice-icon", "component": {"Icon": {"name": {"literalString": "info"}, "color": "#1a73e8"}}},
      {"id": "notice-text", "component": {"Text": {"text": {"path": "/notice"}}}},
      {"id": "results-list", "component": {"List": {"direction": "vertical", "children": {"template": {"componentId": "result-card", "dataBinding": "/alternatives"}}}}},
      {"id": "result-card", "component": {"Card": {"child": "result-row"}}},
      {"id": "result-row", "component": {"Row": {"children": {"explicitList": ["result-thumb", "result-content"]}, "alignment": "center"}}},
      {"id": "result-thumb", "component": {"Image": {"url": {"path": "thumbnail"}, "usageHint": "smallFeature", "fit": "cover"}}},
      {"id": "result-content", "component": {"Column": {"children": {"explicitList": ["result-title", "result-desc", "open-btn"]}, "alignment": "stretch"}}},
      {"id": "result-title", "component": {"Text": {"usageHint": "h3", "text": {"path": "title"}}}},
      {"id": "result-desc", "component": {"Text": {"text": {"path": "description"}}}},
      {"id": "open-btn-label", "component": {"Text": {"text": {"literalString": "View This Article"}}}},
      {"id": "open-btn", "component": {"Button": {"child": "open-btn-label", "primary": true, "action": {"name": "view_alternative", "context": [{"key": "title", "value": {"path": "title"}}]}}}}
    ]
  }},
  {"dataModelUpdate": {
    "surfaceId": "wiki-alternatives",
    "path": "/",
    "contents": [
      {"key": "notice", "valueString": "I found several articles that might answer your question. Please select the most relevant one:"},
      {"key": "alternatives", "valueMap": [
        {"key": "0", "valueMap": [
          {"key": "title", "valueString": "Quantum mechanics"},
          {"key": "description", "valueString": "Fundamental theory in physics"},
          {"key": "thumbnail", "valueString": "https://upload.wikimedia.org/..."}
        ]},
        {"key": "1", "valueMap": [
          {"key": "title", "valueString": "Quantum field theory"},
          {"key": "description", "valueString": "Theoretical framework combining quantum mechanics and special relativity"},
          {"key": "thumbnail", "valueString": "https://upload.wikimedia.org/..."}
        ]}
      ]}
    ]
  }}
]
```

### Key Wikipedia Answer Patterns:
1. **Executive Answer First**: Always start with a Card containing LLM-synthesized 2-4 sentence answer
2. **Synthesize, Don't Truncate**: Write a focused answer addressing the user's question, not just the first paragraph
3. **Source Attribution**: Include "Source: Wikipedia - [Article Title]" as caption
4. **Divider Before Full Article**: Use Divider component to separate quick answer from detailed content
5. **Dynamic Tabs**: Create tabs from the sections array returned by get_wikipedia_answer
6. **Relevance Check**: If article doesn't match intent, show alternatives with Example 8 pattern
"""
