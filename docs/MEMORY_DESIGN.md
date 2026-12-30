# Memory design

One SQLite row per user and session stores a bounded JSON document. Immediate traces reference history IDs. Recent summaries include significance and recovery changes. Consolidate recurring categories into bounded long-term counts. Significant events and recovery history are filtered views. Relationship context is separate from personality.

Default to SQLite in memory. File mode is opt-in. Serialize updates with a connection lock and BEGIN IMMEDIATE for cross-connection writes. Apply lazy expiry and a scope cap. Erase a scope atomically. Reject future schema versions. Hosts must use consistent clocks and registry settings and protect the database and backups.

## Bounds and identity

The default caps are 1,000 scopes and 100 history rows per scope. Each turn holds at most eight events. A trace keeps up to four retained references. Short-term history is the last five retained turns. Significant and recovery views select importance ≥ .5 and positive recovery respectively. Long-term entries hold the last time, maximum importance and a count capped at 10,000 per known kind. They cannot reconstruct evicted episodes. No separate archive exists.

Expiry is lazy. With a TTL, whole scopes are removed when last activity is at or before the cutoff. Remaining traces and categories use their latest update. A profile write can extend the profile's lifetime, but old interactions still expire. On access, including reads, the current history limit and cutoff prune the stored summaries and references together. Setting retention to None disables time expiry, leaving count limits active. Use consistent policies across workers.

## Retry, time and concurrency

Only retained IDs deduplicate. Reusing an ID after eviction, reset or expiry creates a new event. Within that window, even a different valid message with the same ID returns a current projection without relearning or refreshing activity. Use stable opaque IDs for retries. A sequential known retry avoids the classifier. Two concurrent misses may both classify outside the lock. The second ID check and commit share one write transaction, so at most one transition wins while the ID is retained. External callbacks should tolerate duplicate work. Cancel pending host work before deletion to avoid a later submission recreating state.

The time field is the projection clock. The last retained summary supplies genuine event time. Backward clock readings cannot lower stored activity. A profile change settles elapsed recovery at the old rates, then applies the new resilience to remaining traces prospectively. Appraisal guidance expires after 1,800 seconds from the genuine turn. No automatic greeting or attachment inference occurs after absence.

## Recovery and errors

The v1 schema and stored fields are unchanged. Existing profile-only records are supported. A mismatched custom registry, invalid body or incompatible schema raises a descriptive ValueError subclass. Restore the original configuration or a private backup. A reset deletes just the named row without decoding a damaged body. Unknown or unrelated database schemas are rejected. Expiry still applies, so keep backups protected and test restoration with a copy.
