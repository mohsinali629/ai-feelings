# Memory design

One SQLite row per user and session stores a bounded JSON document. Immediate traces reference history IDs. Recent summaries include significance and recovery changes. Consolidate recurring categories into bounded long-term counts. Significant events and recovery history are filtered views. Relationship context is separate from personality.

Default to SQLite in memory. File mode is opt-in. Serialize updates with a connection lock and BEGIN IMMEDIATE for cross-connection writes. Apply lazy expiry and a scope cap. Erase a scope atomically. Reject future schema versions. Hosts must use consistent clocks and registry settings and protect the database and backups.
