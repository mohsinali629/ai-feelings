# Turn sequence

```mermaid
sequenceDiagram
  participant H as Host
  participant E as Engine
  participant S as Store
  H->>H: Cancel on interruption, ignore partials
  H->>E: Final input, scope and stable turn ID
  E->>E: Validate envelope, read clock once
  opt External classifier with explicit ID
    E->>S: Check retained IDs after lazy pruning
    E->>E: Classify unknown turn outside transaction
  end
  E->>S: Begin immediate, reload, prune, check ID
  alt Retained duplicate
    E-->>H: Projected state, replayed true, no sound cues
  else New turn
    E->>E: Recover, appraise, transition, regulate
    E->>S: Persist bounded state and commit
    E-->>H: Guidance after successful commit
    H->>H: Render only a current unconsumed ticket
  end
```

The preflight returns immediately for a known duplicate. A validation or storage failure yields no successful turn. Transactions roll back on error. If a response is lost after commit, retry with the original ID and suppress duplicate playback. See [memory semantics](MEMORY_DESIGN.md).
