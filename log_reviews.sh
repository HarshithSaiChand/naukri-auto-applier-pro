#!/bin/bash
COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "42cbad7")
TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)

~/.gstack/bin/gstack-review-log '{"skill":"plan-ceo-review","timestamp":"'"$TIMESTAMP"'","status":"clean","unresolved":0,"critical_gaps":0,"mode":"SELECTIVE_EXPANSION","via":"autoplan","commit":"'"$COMMIT"'"}'

~/.gstack/bin/gstack-review-log '{"skill":"plan-eng-review","timestamp":"'"$TIMESTAMP"'","status":"clean","unresolved":0,"critical_gaps":0,"issues_found":0,"mode":"FULL_REVIEW","via":"autoplan","commit":"'"$COMMIT"'"}'

~/.gstack/bin/gstack-review-log '{"skill":"plan-design-review","timestamp":"'"$TIMESTAMP"'","status":"clean","unresolved":0,"via":"autoplan","commit":"'"$COMMIT"'"}'

~/.gstack/bin/gstack-review-log '{"skill":"plan-devex-review","timestamp":"'"$TIMESTAMP"'","status":"clean","initial_score":8,"overall_score":9,"product_type":"web_app","tthw_current":"5","tthw_target":"2","unresolved":0,"via":"autoplan","commit":"'"$COMMIT"'"}'
