# conversation-insights

**Extract structured analytics from unstructured conversations at scale.**

A production-grade NLP pipeline that uses LLMs to extract structured, taxonomy-constrained insights from customer support conversations — topics, sentiment, root causes, resolution status, churn risk, and more.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Pipeline Orchestrator                          │
│                    (ThreadPoolExecutor)                           │
├──────────┬──────────────┬──────────────┬───────────────────────┤
│ Preprocess│  LLM Batch   │ Parse Output │  Usage Logger          │
│           │              │              │                        │
│ • HTML    │ • Cached     │ • Schema     │ • Token tracking       │
│ • Emoji   │   prefix     │   normalize  │ • Cost estimation      │
│ • Lexicon │ • Per-row    │ • Expand to  │ • Success rates        │
│ • Chat    │   suffix     │   records    │ • JSONL + summary      │
│   words   │ • JSON out   │              │                        │
└──────────┴──────────────┴──────────────┴───────────────────────┘
```

### Key Design Patterns

| Pattern | Implementation |
|---------|---------------|
| **Cached prefix + per-row suffix** | Static system prompt (taxonomy, rules) cached once; only transcript varies per call |
| **Taxonomy-constrained classification** | Topics and root causes must match YAML-defined allowlists |
| **Concurrent batch processing** | ThreadPoolExecutor with configurable workers (default: 10) |
| **Structured JSON output** | Enforced schema with graceful fallback for missing fields |
| **Deterministic preprocessing** | Text cleanup only — no label inference before LLM |
| **Usage logging** | Per-row token tracking, cost estimation, success rates |

## Quick Start

```bash
git clone https://github.com/aniketmahurkar/conversation-insights.git
cd conversation-insights
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run demo (no API key needed — uses fallback mode)
python demo/run_demo.py

# With LLM (set your API key)
export OPENAI_API_KEY="sk-..."
python demo/run_demo.py
```

## Project Structure

```
conversation-insights/
├── src/
│   ├── config.py           # Pipeline configuration
│   ├── preprocess.py       # Text cleanup (HTML, emoji, lexicons)
│   ├── llm_job.py          # LLM calls (cached prefix + suffix)
│   ├── parse_output.py     # JSON schema normalization
│   ├── usage_logger.py     # Token/cost tracking
│   ├── main_job.py         # Pipeline orchestrator
│   └── prompts/
│       ├── analysis_prefix.md   # System prompt (cached per batch)
│       └── analysis_suffix.md   # Per-row template
├── config/
│   ├── topics.yaml         # Topic taxonomy (20 categories)
│   ├── root_causes.yaml    # Root cause taxonomy (15 categories)
│   └── lexicons.yaml       # Phrase/chat/emoticon normalization
├── demo/
│   └── run_demo.py         # Synthetic conversation demo
└── output/                 # Generated results
```

## Output Schema

Each conversation produces a structured record with these fields:

| Field | Type | Description |
|-------|------|-------------|
| summary | string | 1-3 sentence summary of main issue |
| sentiment | string | Positive / Negative / Neutral |
| sentiment_score | float | -1.0 to 1.0 |
| emotions | list | Distinct customer emotions |
| primary_topic | string | First expressed issue (from taxonomy) |
| all_topics | list | All topics in order (from taxonomy) |
| root_cause_labels | list | Why the issue occurred (from taxonomy) |
| root_cause_category | list | People / Process / Product |
| root_cause_details | string | 1-sentence explanation |
| quality_score | int | 1-5 interaction quality |
| agent_actions | list | Normalized agent actions |
| resolution_status | string | resolved / unresolved |
| resolution_summary | string | Final outcome |
| self_service_indicator | string | self-serviceable / not self-serviceable |
| complaint_category | string | Complaint type if present |
| churn_risk | string | High / Medium / empty |
| keywords | list | Key terms from conversation |

## Configuration

### Taxonomies (`config/topics.yaml`, `config/root_causes.yaml`)

The LLM is constrained to classify into predefined categories only. Add/remove items to customize for your domain:

```yaml
# config/topics.yaml
items:
  - billing inquiry
  - payment issue
  - account access
  - technical error
  # ... add your own
```

### Lexicons (`config/lexicons.yaml`)

Preprocessing normalizations applied before LLM analysis:

```yaml
phrases:
  "can't log in": "cannot login"
chat_words:
  "u": "you"
  "pls": "please"
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_MODEL` | gpt-4o-mini | LLM model to use |
| `LLM_TEMPERATURE` | 0.3 | Generation temperature |
| `MAX_WORKERS` | 10 | Concurrent LLM calls |
| `MAX_RETRIES` | 3 | Retries per failed call |
| `OPENAI_API_KEY` | — | API key (or ANTHROPIC_API_KEY) |

## LLM Providers

Uses [litellm](https://github.com/BerriAI/litellm) — supports OpenAI, Anthropic, Google Gemini, local models, and 100+ providers.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
