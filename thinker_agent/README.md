# Thinker Agent

A simple research agent that performs deep research on any topic and returns a quality summary with citations.

## Overview

The Thinker Agent takes a simple text query and:
1. **Conducts Deep Research** - Performs comprehensive web searches from multiple angles
2. **Collects Citations** - Automatically tracks and organizes all sources
3. **Generates Summary** - Creates a well-structured, comprehensive summary with proper citations

## Features

- **Simple Input**: Just provide a text query - no complex setup needed
- **Deep Research**: Conducts multiple searches from different perspectives
- **Automatic Citations**: Tracks and cites all sources automatically
- **Quality Summaries**: Well-organized, comprehensive summaries
- **Source Classification**: Automatically categorizes sources (Academic, News, Financial, etc.)

## Architecture

```
thinker_agent/
├── __init__.py          # Package exports
├── config.py            # Configuration (models, settings)
├── thinker.py           # Main agent and pipeline
└── README.md            # This file
```

## Usage

### Basic Usage

```python
from thinker_agent import thinker_agent

# Simple text query
query = "What are the latest developments in quantum computing?"

# Run the agent
result = thinker_agent.run(query)

# Access the summary
summary = result.get("research_summary")
print(summary)
```

### Example Query

```python
query = "Explain the impact of AI on healthcare in 2024"
result = thinker_agent.run(query)
```

### Output Format

The agent returns a markdown summary with:
- Clear title and overview
- Organized sections with key findings
- Proper citations throughout (automatically converted to numbered references)
- References section at the end with clickable links

## Pipeline Flow

1. **Research Agent**:
   - Analyzes the query
   - Conducts multiple web searches from different angles
   - Gathers comprehensive information
   - Tracks all sources with citations

2. **Summary Composer**:
   - Organizes research findings
   - Creates a structured summary
   - Ensures all facts are properly cited
   - Generates a quality output

3. **Citation Processing**:
   - Automatically converts citation tags to numbered references
   - Creates a References section
   - Links citations to sources

## Citation System

The agent uses an automatic citation system:
- Sources are tagged with `<cite source="src-1" />` format during research
- Citations are automatically converted to numbered links: [1], [2], [3]
- References section includes clickable links to all sources
- Sources are classified by type (Academic, News Media, Financial, etc.)

## Configuration

Edit `config.py` to adjust:
- `research_model`: Model for conducting research (default: Gemini 2.5 Flash)
- `summary_model`: Model for generating summaries (default: GPT-5 Mini)
- `run_config`: Streaming and execution settings

## Source Classification

Sources are automatically classified as:
- **Academic**: Research papers, academic journals
- **News Media**: News outlets and publications
- **Financial**: Financial reports, market data
- **Business Database**: Company databases
- **Social Media**: Social platforms
- **Company Official**: Official company sources
- **Industry/Other**: Other industry sources

## Example Output Structure

```markdown
# Quantum Computing Developments: Recent Advances and Applications

## Overview
This summary covers the latest developments in quantum computing...

## Key Findings

### Hardware Improvements
Recent breakthroughs have led to more stable qubits<cite source="src-1" />...

### Software and Algorithms
New algorithms have improved error correction<cite source="src-2" />...

## Conclusions
- Key takeaway 1
- Key takeaway 2

## References

[1] Quantum Computing Report - https://example.com/quantum-report
[2] Nature Quantum Information - https://example.com/nature-article
```

## Requirements

- Python 3.8+
- Google ADK (Agent Development Kit)
- OpenAI API or equivalent LLM access
- Google Generative AI API access

## Comparison to Brainstorming Agent

The Thinker Agent is simpler than the Brainstorming Agent:
- **No MongoDB storage** - Returns results directly
- **No HTML generation** - Focuses on markdown summaries
- **No complex pipelines** - Just research → summary
- **Simple input** - Just a text query, no structured data needed
- **Direct output** - Returns the summary immediately

## License

Part of the agent development framework.

