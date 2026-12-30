# Architecture

```mermaid
flowchart LR
  Host --> SDK
  Demo --> REST --> SDK
  Client --> MCP --> SDK
  SDK --> Appraisal --> Transition
  Registry --> Transition
  Personality --> Transition
  Transition <--> SQLite
  Transition --> Regulation
  Regulation --> Guidance
  Regulation --> Voice
  Voice --> Renderer
```

Use a synchronous Python library with one atomic transaction per scope update. Keep transport and media lifecycles outside the library. Flat modules separate each responsibility without a framework. The engine simulates style and has no authority to take actions.
