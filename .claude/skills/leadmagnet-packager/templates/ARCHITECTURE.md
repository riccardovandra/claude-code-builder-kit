# {{PACKAGE_NAME}} - Architecture

System architecture and data flow documentation.

---

## Overview

This package implements an automated outbound campaign system using Claude Code skills and commands.

---

## Components

| Name | Type | Description |
| ---- | ---- | ----------- |

{{COMPONENTS_TABLE}}

---

## Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    OUTREACH COMMAND                             │
│                    (Orchestrator)                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 1: FIND LEADS                                            │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │   Search    │ -> │   Enrich    │ -> │  Database   │         │
│  │  (Prospeo)  │    │  (Emails)   │    │  (Dedup)    │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│  Output: enriched-leads.json                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 2: GENERATE SEQUENCE                                     │
│  ┌─────────────┐    ┌─────────────┐                            │
│  │  Strategy   │ -> │  Sequence   │                            │
│  │ (Framework) │    │ (4 emails)  │                            │
│  └─────────────┘    └─────────────┘                            │
│  Output: campaign-sequence.md                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 3: REVIEW (Human in the loop)                           │
│  - Preview emails                                               │
│  - Approve/modify sequence                                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 4: PUSH TO PLATFORM                                      │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │  Create     │ -> │    Add      │ -> │    Save     │         │
│  │  Campaign   │    │   Leads     │    │  Sequence   │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│  Output: Live campaign in SmartLead                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## API Dependencies

| Service   | Purpose                    | Required Key        |
| --------- | -------------------------- | ------------------- |
| Prospeo   | Lead search and enrichment | `PROSPEO_API_KEY`   |
| SmartLead | Email campaign management  | `SMARTLEAD_API_KEY` |

---

## File Outputs

| Phase | Output File            | Description                          |
| ----- | ---------------------- | ------------------------------------ |
| Find  | `enriched-leads.json`  | Leads with verified emails           |
| Write | `campaign-sequence.md` | Email sequence (4 emails, 2 threads) |
| Push  | Campaign in SmartLead  | Ready to launch                      |

---

## Local Database

The system maintains a local SQLite database for:

- **Deduplication**: Prevents contacting the same person twice
- **90-day rule**: Won't re-contact within 90 days
- **Credit optimization**: Avoids duplicate API calls

---

## Customization Points

1. **Lead Search Criteria**: Modify `find-leads/templates/*.yaml`
2. **Banned Words**: Update `output-styles/BANNED.md`
3. **Sending Schedule**: Configure in SmartLead after push

---

Generated on {{DATE}}
