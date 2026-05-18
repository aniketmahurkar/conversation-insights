# conversation-insights

**Extract structured analytics from unstructured conversations — any industry, any domain.**

A production-grade NLP pipeline that uses LLMs to extract structured, taxonomy-constrained insights from text conversations. Works across e-commerce, telecom, SaaS, fintech, healthcare, travel, and any other domain.

## What It Extracts

From any conversation, the pipeline produces:

| Field | Description |
|-------|-------------|
| summary | 1-3 sentence summary |
| sentiment | Positive / Negative / Neutral |
| intent | get help, complain, request change, cancel, etc. |
| primary_topic | Classified from your taxonomy |
| root_cause | Why the issue occurred (People/Process/Product/Technology) |
| resolution_status | resolved / unresolved / partial |
| churn_risk | High / Medium / none |
| quality_score | 1-5 interaction quality |
| keywords | Key terms for search/aggregation |
| + 10 more fields | See full schema below |

## Quick Start

```bash
git clone https://github.com/aniketmahurkar/conversation-insights.git
cd conversation-insights
pip install -r requirements.txt

# Run demo (6 industries, no API key needed — uses fallback mode)
python demo/run_demo.py

# With LLM
export OPENAI_API_KEY="sk-..."
python demo/run_demo.py
```

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Pipeline Orchestrator                          │
│                    (ThreadPoolExecutor, 10 workers)               │
├──────────┬──────────────┬──────────────┬───────────────────────┤
│ Preprocess│  LLM Batch   │ Parse Output │  Usage Logger          │
│           │              │              │                        │
│ • HTML    │ • Cached     │ • Schema     │ • Token tracking       │
│ • Emoji   │   prefix     │   normalize  │ • Success rates        │
│ • Lexicon │ • Per-row    │ • Expand to  │ • JSONL + summary      │
│ • Chat    │   suffix     │   records    │                        │
│   words   │ • JSON out   │              │                        │
└──────────┴──────────────┴──────────────┴───────────────────────┘
```

### Key Design Patterns

| Pattern | Why |
|---------|-----|
| **Cached prefix + per-row suffix** | Static system prompt cached once; only text varies per call — saves tokens |
| **Taxonomy-constrained classification** | Topics/root causes from YAML allowlists — consistent, aggregatable |
| **Concurrent batch processing** | ThreadPoolExecutor (10 workers) — processes thousands of conversations |
| **Structured JSON output** | Enforced schema with graceful fallback for missing fields |
| **Domain-agnostic** | Swap taxonomy YAML files to adapt to any industry |

## Demo: Multi-Industry

The demo processes conversations from 6 industries:

```
$ python demo/run_demo.py

Processing 6 conversations across 6 industries...

ID           Industry     Topic                        Sentiment  Resolution
--------------------------------------------------------------------------------
ecom_001     e-commerce   shipping and delivery        Negative   resolved
telco_001    telecom      outage and downtime          Negative   resolved
saas_001     saas         integration and compatibility Negative  partial
fin_001      fintech      billing and payments         Negative   resolved
health_001   health-tech  integration and compatibility Neutral   resolved
travel_001   travel       cancellation                 Neutral    resolved
```

## Project Structure

```
conversation-insights/
├── src/
│   ├── main_job.py         # Pipeline orchestrator (ThreadPoolExecutor)
│   ├── preprocess.py       # Text cleanup (HTML, emoji, lexicons)
│   ├── llm_job.py          # LLM calls (cached prefix + suffix pattern)
│   ├── parse_output.py     # JSON schema normalization
│   ├── usage_logger.py     # Token/cost tracking
│   ├── config.py           # Environment-based configuration
│   └── prompts/
│       ├── analysis_prefix.md   # System prompt (cached per batch)
│       └── analysis_suffix.md   # Per-row template
├── config/
│   ├── topics.yaml         # Topic taxonomy (20 categories, customizable)
│   ├── root_causes.yaml    # Root cause taxonomy (17 categories)
│   └── lexicons.yaml       # Text normalization rules
└── demo/
    └── run_demo.py         # Multi-industry demo (6 conversations)
```

## Customizing for Your Domain

Swap the taxonomy files to adapt to any industry:

```yaml
# config/topics.yaml — for a healthcare company
items:
  - appointment scheduling
  - prescription refill
  - insurance coverage
  - lab results
  - referral request
  - billing dispute
  # ...
```

```yaml
# config/topics.yaml — for a gaming company
items:
  - account banned
  - in-app purchase
  - matchmaking issue
  - server lag
  - bug report
  - feature request
  # ...
```

The LLM is constrained to classify into your defined categories only.

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_MODEL` | gpt-4o-mini | LLM model (any litellm-supported model) |
| `LLM_TEMPERATURE` | 0.3 | Low = consistent classification |
| `MAX_WORKERS` | 10 | Concurrent LLM calls |
| `MAX_RETRIES` | 3 | Retries per failed call |
| `OPENAI_API_KEY` | — | Or `ANTHROPIC_API_KEY`, `GEMINI_API_KEY` |

## Full Output Schema

| Field | Type | Description |
|-------|------|-------------|
| summary | string | 1-3 sentence summary |
| sentiment | string | Positive / Negative / Neutral |
| sentiment_score | float | -1.0 to 1.0 |
| emotions | list | Distinct emotions expressed |
| primary_topic | string | First issue (from taxonomy) |
| all_topics | list | All topics in order |
| root_cause_labels | list | Why it occurred (from taxonomy) |
| root_cause_category | list | People / Process / Product / Technology |
| root_cause_details | string | 1-sentence explanation |
| quality_score | int | 1-5 interaction quality |
| actions_taken | list | Normalized responder actions |
| resolution_status | string | resolved / unresolved / partial |
| resolution_summary | string | Final outcome |
| self_service_indicator | string | self-serviceable / not |
| self_service_markers | list | Reasons why |
| complaint_category | string | Complaint type if present |
| churn_risk | string | High / Medium / empty |
| churn_reason | string | Why churn risk exists |
| keywords | list | Key terms |
| intent | string | get help / complain / cancel / etc. |

## LLM Providers

Uses [litellm](https://github.com/BerriAI/litellm) — supports OpenAI, Anthropic, Google Gemini, Mistral, local models, and 100+ providers.

## License

MIT
