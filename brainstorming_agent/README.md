# Brainstorming Agent

A specialized agent that transforms brainstorming ideas into comprehensive, polished reports in both markdown and HTML formats.

## Overview

The Brainstorming Agent takes half-baked ideas and suggestions and expands them into:
1. **Markdown Reports** - Well-structured, attractive markdown documents
2. **HTML Reports** - Beautiful, professional HTML reports with dynamic color schemes

## Features

- **Smart Classification**: Automatically determines if ideas are products, research projects, or business plans
- **Dynamic Color Schemes**: HTML reports automatically select from 6 professional color schemes:
  - **Executive Blue** - For corporate and business plans
  - **Tech Silver** - For technology and startups
  - **Creative Sunset** - For creative and marketing projects
  - **Eco Forest** - For sustainability and health initiatives
  - **Royal Violet** - For luxury, education, and design
  - **Minimal Charcoal** - For professional and minimalist themes
- **Comprehensive Reports**: Expands ideas into full reports with sections on:
  - Executive Summary
  - Core Concept & Innovation
  - Market Analysis & Opportunity
  - Implementation Strategy
  - Expected Outcomes & Impact
  - Next Steps & Recommendations

## Architecture

```
brainstorming_agent/
├── agent.py                      # Main agent and pipeline
├── config.py                     # Configuration
├── sub_agents/
│   └── brainstorming_report/
│       ├── __init__.py
│       ├── brainstorming_report_agent.py  # Report generation agents
│       └── html_template.py              # Color scheme definitions
├── tools/
│   └── mongoupload.py            # MongoDB storage
└── README.md                      # This file
```

## Usage

### Basic Usage

```python
from brainstorming_agent import root_agent

# Input your brainstorming ideas
input_data = {
    "client_id": "project-123",
    "ideas": """
    An AI-powered personal finance assistant that helps users:
    - Track spending automatically
    - Provide budgeting recommendations
    - Suggest investment opportunities
    - Analyze financial habits
    """
}

# Run the agent
result = root_agent.run(input_data)
```

### Pipeline Flow

1. **Input Analyzer** - Extracts and analyzes the input ideas
2. **Project Creator** - Creates a MongoDB project document
3. **Idea Processor** - Structures and classifies the ideas
4. **Brainstorming Agent** - Generates reports:
   - Markdown report composer
   - HTML report composer with color scheme selection
5. **Storage** - Automatically saves both reports to MongoDB

## Color Scheme Selection

The HTML report composer intelligently selects a color scheme based on content:

- **Technology/Startups**: Tech Silver
- **Business Plans**: Executive Blue
- **Creative Projects**: Creative Sunset
- **Sustainability/Health**: Eco Forest
- **Education/Luxury**: Royal Violet
- **Professional/Tech**: Minimal Charcoal

## Report Types

### Markdown Output

The agent generates comprehensive markdown reports with:
- Executive summary with vision and key objectives
- Core concept deep dive
- Market analysis and competitive landscape
- Implementation strategy with milestones
- Impact assessment and success metrics
- Actionable next steps

### HTML Output

Beautiful, responsive HTML reports with:
- Dynamic color schemes
- Professional styling
- Responsive design
- Interactive elements
- Print-friendly layouts

## Configuration

Edit `config.py` to adjust:
- Model selection (critic, worker, search models)
- Streaming mode
- Max search iterations

## Database Integration

Reports are automatically stored in MongoDB:
- Database: `sales_reports`
- Collection: `brainstorming_reports`
- Fields: `raw_report`, `html_report`

## Example Output

### Input
```
"I have an idea for a mobile app that helps people find vegan restaurants nearby. 
It would use location services and have reviews from the community."
```

### Markdown Report (excerpt)
```markdown
# VegEats - Vegan Restaurant Discovery Platform

## Executive Summary

**Vision:** Connect vegan and plant-based food enthusiasts with quality dining experiences
**Core Innovation:** Location-based discovery with community-driven reviews
**Target Impact:** Vegan community, health-conscious consumers, restaurant owners
**Key Objectives:**
- Build comprehensive vegan restaurant database
- Enable real-time location-based discovery
- Foster community through reviews and ratings
```

### HTML Report
- Automatically selects "Eco Forest" color scheme
- Beautiful gradient header
- Professional layout
- Responsive design
- Ready to save as standalone HTML file

## Requirements

- Python 3.8+
- Google ADK (Agent Development Kit)
- PyMongo for database operations
- OpenAI API or equivalent LLM access

## Contributing

To add new color schemes, edit `sub_agents/brainstorming_report/html_template.py`.

## License

Part of the agent development framework.

