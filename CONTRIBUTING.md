# Contributing

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Adding a New Taxonomy

1. Add items to `config/topics.yaml` or `config/root_causes.yaml`
2. Run the demo to verify: `python demo/run_demo.py`

## Adding a New Output Field

1. Add the field to `OUTPUT_SCHEMA` in `src/parse_output.py`
2. Add extraction instructions to `src/prompts/analysis_prefix.md`
3. Update the JSON schema section in the prompt

## Code Style

- Python: PEP 8
- Type hints on public functions
- Docstrings on modules
