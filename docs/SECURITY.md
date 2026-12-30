# Threat model

Attackers can submit text, malformed events, oversized data or replayed turns. Use bounded validation, parameterized SQL, local authentication and data-only configuration. Treat extensions and storage paths as trusted operator inputs. Limit replay protection to retained IDs. Keep a single principal per adapter. Protect credentials and do not enable cross-origin access.

Local administrators, compromised hosts, database backups, malicious Python plugins and provider retention are outside this boundary. Do not expose development servers to the internet. Use separate OS accounts or databases where tenants distrust the operator.
