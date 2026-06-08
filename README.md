# Legal AI Tools

Claude-powered pipeline scripts for solo and small law firms. Each script runs independently — no app required, just an Anthropic API key.

## Scripts

### [intake-pipeline](./intake-pipeline/)
Two-step pipeline: turns messy client intake notes into structured matter data (parties, damages, SOL deadline, missing info flags).

→ [Full walkthrough + interactive demo](https://nilebuildsai.com/blog/building-a-legal-intake-pipeline)

### [demand-letter](./demand-letter/)
Two-step pipeline: takes structured matter data and produces a first-draft demand letter with inline source citations and review flags.

→ [Full walkthrough + interactive demo](https://nilebuildsai.com/blog/demand-letter-generator)

## Setup

```bash
pip install anthropic
export ANTHROPIC_API_KEY=your_key_here
```

Then run any script directly:

```bash
python intake-pipeline/pipeline.py
python demand-letter/pipeline.py
```

## More

Built by [Nile Henry](https://nilebuildsai.com) — follow along for new pipelines as they ship.
