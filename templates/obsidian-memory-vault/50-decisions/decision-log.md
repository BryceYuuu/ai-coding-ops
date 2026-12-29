---
type: decision-log
---

# Decision Log

When a newer decision replaces an older one, mark the older entry explicitly as superseded instead of silently deleting history.

## YYYY-MM-DD — Weekly Incremental Memory Sync
- **Decision**: Run memory compaction once weekly in bounded batches instead of daily full syncs.
- **Supersedes**: Daily full-vault sync.
- **Reason**: Reduces churn and filters out temporary decisions before they harden into global rules.
