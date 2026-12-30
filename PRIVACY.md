# Privacy controls

The engine simulates emotion locally. No telemetry, microphone access, account, language model or network call is needed. The demo uses loopback and a temporary browser session token. External classifiers, tools, model APIs, clients or loggers you attach have their own data practices. Send them only what you intend.

A scope is a pair of opaque identifiers. Never put names, secrets or free text in IDs. State includes timestamps, affect labels, estimates, personality, relationships, turn IDs and structured summaries. No message bodies or audio are saved. Even these summaries may be sensitive. File persistence is opt-in and unencrypted. Use a private directory and protect backups.

History defaults to 100 turns and the store to 1,000 scopes. With the default 30-day retention, expired scopes are removed on next store access. History, traces and categories expire on access by last activity. Active aggregates such as familiarity can outlive individual events. This is lazy cleanup, not guaranteed physical erasure by a deadline. A demo or adapter process has one shared scope. Do not share its token or database among unrelated users.

Use export_user_data for a session, forget_memories to clear learned state and retain personality, or reset to erase the entire session. Repeat for each owned session. Remove separate backups and exports independently.
