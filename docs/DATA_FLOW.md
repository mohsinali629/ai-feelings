# Turn sequence

```mermaid
sequenceDiagram
  participant H as Host
  participant E as Engine
  participant S as Store
  H->>H: cancel on interruption, ignore partials
  H->>E: finalized turn and trusted scope
  E->>E: validate, appraise, discard text
  E->>S: begin and load scope
  E->>E: expire, decay, deduplicate, apply signals
  E->>S: persist bounded summaries and commit
  E-->>H: state and advisory style
  H->>H: apply supported controls and render
```

A read projects recovery to the clock without creating a new interaction. Host tools may run conditionally. For predictable timing call the SDK at the turn boundary.
