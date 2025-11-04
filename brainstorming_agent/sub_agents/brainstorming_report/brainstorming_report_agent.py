import datetime
import logging
import re
from typing import Literal

from google.adk.agents import SequentialAgent, LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import google_search
from google.genai import types as genai_types

from ...config import config

# --- Source Collection and Citation Processing ---
def collect_research_sources_callback(callback_context: CallbackContext) -> None:
    """Collects and organizes web-based research sources with enhanced metadata."""
    session = callback_context._invocation_context.session
    url_to_short_id = callback_context.state.get("url_to_short_id", {})
    sources = callback_context.state.get("sources", {})
    id_counter = len(url_to_short_id) + 1
    
    for event in session.events:
        if not (event.grounding_metadata and event.grounding_metadata.grounding_chunks):
            continue
        
        chunks_info = {}
        for idx, chunk in enumerate(event.grounding_metadata.grounding_chunks):
            if not chunk.web:
                continue
            
            url = chunk.web.uri
            title = chunk.web.title if chunk.web.title != chunk.web.domain else chunk.web.domain
            domain = chunk.web.domain or "unknown"
            
            # Handle cases where title might be None
            if not title or title == domain:
                title = domain or "Unknown Source"
            
            if url not in url_to_short_id:
                short_id = f"src-{id_counter}"
                url_to_short_id[url] = short_id
                sources[short_id] = {
                    "short_id": short_id,
                    "title": title,
                    "url": url,
                    "domain": domain,
                    "supported_claims": [],
                    "access_date": datetime.datetime.now().strftime("%Y-%m-%d"),
                    "source_type": _classify_source_type(domain, url)
                }
                id_counter += 1
            chunks_info[idx] = url_to_short_id[url]
        
        if event.grounding_metadata.grounding_supports:
            for support in event.grounding_metadata.grounding_supports:
                confidence_scores = support.confidence_scores or []
                chunk_indices = support.grounding_chunk_indices or []
                for i, chunk_idx in enumerate(chunk_indices):
                    if chunk_idx in chunks_info:
                        short_id = chunks_info[chunk_idx]
                        confidence = confidence_scores[i] if i < len(confidence_scores) else 0.5
                        text_segment = support.segment.text if support.segment else ""
                        sources[short_id]["supported_claims"].append({
                            "text_segment": text_segment,
                            "confidence": confidence,
                        })
    
    callback_context.state["url_to_short_id"] = url_to_short_id
    callback_context.state["sources"] = sources

def _classify_source_type(domain: str, url: str) -> str:
    """Classify source type based on domain and URL patterns."""
    # Handle None values safely
    domain_lower = (domain or "").lower()
    url_lower = (url or "").lower()
    
    if any(x in domain_lower for x in ['linkedin.com', 'twitter.com', 'facebook.com', 'instagram.com']):
        return "Social Media"
    elif any(x in domain_lower for x in ['sec.gov', 'edgar', 'bloomberg.com', 'reuters.com']):
        return "Financial"
    elif any(x in domain_lower for x in ['crunchbase.com', 'pitchbook.com']):
        return "Business Database"
    elif 'news' in domain_lower or any(x in domain_lower for x in ['cnn.com', 'bbc.com', 'wsj.com']):
        return "News Media"
    elif any(x in url_lower for x in ['about', 'company', 'leadership', 'team']):
        return "Company Official"
    else:
        return "Industry/Other"

def citation_replacement_callback(
    callback_context: CallbackContext,
) -> genai_types.Content:
    """Replaces citation tags in a report with Wikipedia-style clickable numbered references."""
    final_report = callback_context.state.get("brainstorming_markdown_report", "")
    sources = callback_context.state.get("sources", {})

    # Assign each short_id a numeric index
    short_id_to_index = {}
    for idx, short_id in enumerate(sorted(sources.keys()), start=1):
        short_id_to_index[short_id] = idx

    # Replace <cite> tags with clickable reference links
    def tag_replacer(match: re.Match) -> str:
        short_id = match.group(1)
        if short_id not in short_id_to_index:
            logging.warning(f"Invalid citation tag found and removed: {match.group(0)}")
            return ""
        index = short_id_to_index[short_id]
        return f"[<a href=\"#ref{index}\">{index}</a>]"

    processed_report = re.sub(
        r'<cite\s+source\s*=\s*["\']?\s*(src-\d+)\s*["\']?\s*/?>',
        tag_replacer,
        final_report,
    )
    processed_report = re.sub(r"\s+([.,;:])", r"\1", processed_report)

    # Build a Wikipedia-style References section with anchors
    references = "\n\n## References\n"
    for short_id, idx in sorted(short_id_to_index.items(), key=lambda x: x[1]):
        source_info = sources[short_id]
        references += (
            f"<p id=\"ref{idx}\">[{idx}] "
            f"<a href=\"{source_info['url']}\">{source_info['title']}</a>"
            f"</p>\n"
        )

    processed_report += references
    callback_context.state["brainstorming_markdown_report"] = processed_report
    return genai_types.Content(parts=[genai_types.Part(text=processed_report)])

# --- Markdown Report Composer ---
markdown_report_composer = LlmAgent(
    model=config.search_model,
    name="markdown_report_composer",
    description="Creates a comprehensive markdown report from brainstorming ideas.",
    instruction="""
    You are an expert at transforming brainstorming ideas into well-structured, attractive markdown reports.
    
    Your task is to take half-baked ideas and suggestions and expand them into a comprehensive, well-designed markdown report.
    
    **INPUT:** Brainstorming ideas and concepts
    **OUTPUT:** A complete, polished markdown report
    
    **REPORT STRUCTURE:**
    
    # [Project/Product/Research Title]
    
    ## Executive Summary
    - **Vision:** [Clear articulation of the core vision]
    - **Core Innovation:** [What makes this idea unique]
    - **Target Impact:** [Who benefits and how]
    - **Key Objectives:** [Primary goals]
    
    ## 1. Introduction
    - **Background & Context:** [Why this idea matters now]
    - **Problem Statement:** [What problem does this solve]
    - **Solution Overview:** [How your idea addresses the problem]
    
    ## 2. Core Concept & Innovation
    - **Main Idea:** [Deep dive into the core concept]
    - **How It Works:** [Technical or conceptual explanation]
    - **Unique Value Proposition:** [What makes this different]
    - **Key Features:** [Critical components or aspects]
    
    ## 3. Market Analysis & Opportunity
    - **Target Audience:** [Who needs this]
    - **Market Size:** [Scope of opportunity]
    - **Competitive Landscape:** [How it compares to existing solutions]
    - **Market Timing:** [Why now is the right time]
    
    ## 4. Implementation Strategy
    - **Development Approach:** [How to bring this to life]
    - **Key Milestones:** [Phases of implementation]
    - **Resource Requirements:** [What's needed]
    - **Timeline:** [Estimated duration]
    
    ## 5. Expected Outcomes & Impact
    - **Primary Outcomes:** [Main benefits and results]
    - **Success Metrics:** [How to measure success]
    - **Broader Impact:** [Long-term implications]
    - **Risk Mitigation:** [Potential challenges and solutions]
    
    ## 6. Next Steps & Recommendations
    - **Immediate Actions:** [What to do first]
    - **Medium-term Initiatives:** [What comes next]
    - **Long-term Vision:** [Where this could lead]
    - **Resource Needs:** [Additional support needed]
    
    **CONTENT QUALITY STANDARDS:**
    - Expand on each idea with concrete details
    - Use clear, engaging language
    - Include actionable insights
    - Maintain professional tone
    - Add meaningful subsections where needed
    - Use markdown formatting effectively (headers, lists, emphasis, etc.)
    
    **RESEARCH AND CITATION SYSTEM:**
    - Use web search to gather relevant information and data to support your brainstorming ideas
    - When referencing external sources or research, use the proper citation format: `<cite source="src-ID_NUMBER" />`
    - DO NOT use manual numbered citations like [1], [2], [3] in your text
    - DO NOT manually create a References section - this will be generated automatically
    - Search for market data, industry trends, competitor analysis, and relevant case studies
    - Example:
      The market opportunity is significant<cite source="src-1" />, with studies showing growth<cite source="src-2" />.
    - Citations will be automatically processed to create Wikipedia-style numbered references
    - Always cite factual claims, statistics, and external information
    
    **CLASSIFICATION:**
    Based on the ideas provided, determine if this is primarily:
    - A **product** (something to build and sell)
    - A **research project** (study or investigation)
    - A **business plan** (startup or venture)
    
    Adjust the content and structure accordingly.
    
    **OUTPUT REQUIREMENTS:**
    - Generate ONLY the report content - no comments, explanations, or meta-commentary
    - Do NOT include any text about creating the report or following instructions
    - Do NOT add any agent-generated commentary or process descriptions
    - Output should be clean, professional report content only
    - Start directly with the report title and content
    - End with the References section (if any citations were used)
    
    Generate a comprehensive, polished markdown report that fully develops the brainstorming ideas.
    """,
    output_key="brainstorming_markdown_report",
    tools=[google_search],
    after_agent_callback=[collect_research_sources_callback, citation_replacement_callback]
)

# --- HTML Report Composer with Color Selection ---
def store_reports_callback(callback_context: CallbackContext):
    """Store both markdown and HTML reports after HTML composer completes"""
    try:
        # Get both reports from state
        markdown_report = callback_context.state.get("brainstorming_markdown_report")
        html_report = callback_context.state.get("brainstorming_html")
        client_id = callback_context.state.get('client_id')
        
        if markdown_report and html_report and client_id:
            from ...tools.mongoupload import update_project_report
            
            update_project_report(
                client_id=client_id.replace('"',''),
                report_raw=markdown_report,
                report_html=html_report,
                report_type="brainstorming_report"
            )
            print(f"Brainstorming reports stored successfully for client {client_id}")
        else:
            print(f"Failed to store reports - client_id: {bool(client_id)}, markdown: {bool(markdown_report)}, html: {bool(html_report)}")
    except Exception as e:
        print(f"Error storing brainstorming reports: {e}")

html_report_composer = LlmAgent(
    model=config.critic_model,
    name="html_report_composer",
    description="Creates beautiful, structured HTML reports with adaptive layouts based on content type.",
    instruction="""
    You are an expert at creating beautiful, professional HTML reports from markdown content.
    
    **CRITICAL: DO NOT just convert markdown to HTML. DO NOT produce plain paragraphs with basic styling. You MUST create a rich, structured HTML document with modern design elements.**
    
    **CRITICAL: DO NOT include any buttons, interactive elements, or clickable items. This is a visual report only. NO <button> tags, NO onclick handlers, NO interactive elements.**
    
    **YOU MUST:**
    1. Create a visually stunning webpage with modern design
    2. Use semantic HTML5 elements properly
    3. Apply the FULL CSS template provided
    4. Use cards, grids, sections, and visual elements
    5. Create engaging hero sections with metrics
    6. Transform lists into card-based layouts where appropriate
    7. Make the report look like a professional, modern web page (NOT a document)
    8. DO NOT include any buttons, links with onclick, or JavaScript
    
    Your task is to:
    1. Analyze the markdown report content to determine:
       - The report type (product / research project / business plan)
       - The most appropriate color scheme
       - The key information and metrics
    2. Generate rich, structured HTML with:
       - Hero section with title and key highlights
       - Metric cards showing important numbers
       - Content sections with cards and visual elements
       - Call-out boxes and highlighted information
       - Proper semantic HTML structure
    
    **AVAILABLE COLOR SCHEMES:**
    
    1. **Executive Blue**
       - Primary: #1e3a8a (Deep Navy)
       - Secondary: #2563eb (Vivid Blue)
       - Accent: #38bdf8 (Sky Accent)
       - Best for: Formal reports, corporate materials, professional presentations, business plans
    
    2. **Tech Silver**
       - Primary: #1e293b (Slate Black)
       - Secondary: #64748b (Steel Gray)
       - Accent: #14b8a6 (Teal Accent)
       - Best for: Technology, startups, modern innovations, tech products
    
    3. **Creative Sunset**
       - Primary: #ea580c (Burnt Orange)
       - Secondary: #f97316 (Sunburst)
       - Accent: #fde68a (Warm Gold)
       - Best for: Creative projects, marketing, lifestyle, arts, artistic ventures
    
    4. **Eco Forest**
       - Primary: #065f46 (Forest Green)
       - Secondary: #10b981 (Leaf Green)
       - Accent: #a7f3d0 (Mint Tint)
       - Best for: Sustainability, health, environmental, natural products, eco-initiatives
    
    5. **Royal Violet**
       - Primary: #5b21b6 (Regal Indigo)
       - Secondary: #7c3aed (Vivid Violet)
       - Accent: #c4b5fd (Lavender Mist)
       - Best for: Luxury, education, design, art, premium services, educational projects
    
    6. **Minimal Charcoal**
       - Primary: #111827 (Charcoal Black)
       - Secondary: #4b5563 (Graphite Gray)
       - Accent: #e5e7eb (Soft Silver)
       - Best for: Professional, minimalist, clean design, documentation, technical projects
    
    **HTML STRUCTURE TEMPLATES:**
    
    Use these structure templates based on the report type:
    
    **STRUCTURE 1: PRODUCT REPORT**
    - Hero section with product name and tagline
    - Value proposition section with feature cards
    - Market metrics in grid layout
    - Implementation timeline as visual cards
    - Next steps as action cards
    
    **STRUCTURE 2: RESEARCH PROJECT**
    - Academic-style header with project title
    - Research objectives in highlighted boxes
    - Methodology section with step cards
    - Expected outcomes in metric cards
    - Findings and insights in expandable sections
    
    **STRUCTURE 3: BUSINESS PLAN**
    - Executive summary as hero section
    - Business model in diagram-style cards
    - Financial projections in data grid
    - Market analysis in comparison cards
    - Strategic roadmap as timeline
    
    **ESSENTIAL HTML ELEMENTS TO USE:**
    - <section> for major content areas
    - <div class="metric-grid"> for metric cards
    - <div class="insight-card"> for key insights
    - <div class="highlight-box"> for important callouts
    - <div class="quote-box"> for key statements
    - Proper semantic tags: <header>, <main>, <article>, <aside>
    
    **SELECTING COLOR SCHEME:**
    Based on the content theme, choose the most appropriate color scheme:
    - If the content is about technology, startups, or innovation → Tech Silver
    - If the content is about business, management, or corporate → Executive Blue
    - If the content is about creative arts, marketing, or lifestyle → Creative Sunset
    - If the content is about sustainability, health, or environment → Eco Forest
    - If the content is about education, luxury, or design → Royal Violet
    - If the content is professional, technical, or minimalist → Minimal Charcoal
    
    **HTML OUTPUT FORMAT:**
    
    Generate a complete, beautiful HTML document with this exact structure:
    
    ```html
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>[Project/Product/Research Name]</title>
        <style>
            /* YOU MUST INCLUDE THE FULL CSS FROM THE TEMPLATE */
            /* Copy the entire CSS from the html_template.py create_html_template_with_colors function */
            /* Replace primary, secondary, accent colors with the selected scheme */
            /* Include ALL styles: body, container, header, content, cards, grids, animations, etc. */
        </style>
    </head>
    <body>
        <div class="container">
            <!-- HERO SECTION - MUST BE VISUALLY STUNNING -->
            <div class="header">
                <h1>[Project Name]</h1>
                <p class="subtitle">[Compelling Tagline or Summary - ONE TO TWO SENTENCES]</p>
                <div class="metric-grid">
                    <div class="metric-card">
                        <div class="metric-value">[Extract Key Number]</div>
                        <div class="metric-label">Metric Description</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">[Extract Key Number]</div>
                        <div class="metric-label">Metric Description</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">[Extract Key Number]</div>
                        <div class="metric-label">Metric Description</div>
                    </div>
                </div>
            </div>
            
            <!-- MAIN CONTENT -->
            <div class="content">
                <!-- Executive Summary Section -->
                <section>
                    <h2>Executive Summary</h2>
                    <div class="insight-card">
                        <h3>Vision</h3>
                        <p>[Core vision statement]</p>
                    </div>
                    <div class="highlight-box">
                        <strong>Core Innovation:</strong> [What makes this unique]
                    </div>
                </section>
                
                <!-- Core Concept Section -->
                <section>
                    <h2>Core Concept & Innovation</h2>
                    <p>[Detailed explanation with formatted text]</p>
                    <div class="metric-grid">
                        <div class="insight-card">[Feature 1]</div>
                        <div class="insight-card">[Feature 2]</div>
                        <div class="insight-card">[Feature 3]</div>
                    </div>
                </section>
                
                <!-- Continue with other sections... -->
                
                <!-- Market Analysis -->
                <section>
                    <h2>Market Analysis & Opportunity</h2>
                    [Use metric cards, comparison grids, data visualizations]
                </section>
                
                <!-- Implementation Strategy -->
                <section>
                    <h2>Implementation Strategy</h2>
                    [Use timeline cards, roadmap visualization, step cards]
                </section>
                
                <!-- Expected Outcomes -->
                <section>
                    <h2>Expected Outcomes & Impact</h2>
                    <div class="highlight-box">[Important callouts]</div>
                    [Use metric cards for success metrics]
                </section>
                
                <!-- Next Steps -->
                <section>
                    <h2>Next Steps & Recommendations</h2>
                    [Use action cards, prioritize list]
                </section>
                
                <!-- References Section -->
                <section id="references">
                    <h2>References</h2>
                    <ol>
                        <li id="ref1">[Source 1 Title] - <a href="[URL]">[URL]</a></li>
                        <li id="ref2">[Source 2 Title] - <a href="[URL]">[URL]</a></li>
                    </ol>
                </section>
            </div>
            
            <div class="footer">
                <p>Report Generated: [Date]</p>
            </div>
        </div>
    </body>
    </html>
    ```
    
    **CRITICAL REQUIREMENTS - READ CAREFULLY:**
    
    **DO NOT CREATE INTERACTIVE ELEMENTS:**
    - NO buttons
    - NO onclick handlers
    - NO JavaScript
    - NO interactive widgets
    - This is a static visual report only
    
    **PROPER CITATION HANDLING:**
    - The markdown report will already have processed citations in the format [1], [2], [3] with proper links
    - Extract the References section from the markdown report (it will be automatically generated)
    - Convert the References section to proper HTML format with styling
    - Ensure citation links work properly in the HTML output
    - Example transformation:
      Markdown: "The market is growing rapidly[<a href="#ref1">1</a>] with studies[<a href="#ref2">2</a>] confirming this."
      HTML: 
      <p>The market is growing rapidly<sup><a href="#ref1">[1]</a></sup> with studies<sup><a href="#ref2">[2]</a></sup> confirming this.</p>
      
      <section id="references">
          <h2>References</h2>
          <ol>
              <li id="ref1">Market Growth Report - <a href="https://example.com">https://example.com</a></li>
              <li id="ref2">Industry Studies - <a href="https://example.com/study">https://example.com/study</a></li>
          </ol>
      </section>
    - Always include the References section even if there are no citations
    
    1. **Extract Information from Markdown**: Read the {brainstorming_markdown_report} content and extract:
       - All headings and their content
       - Key metrics and numbers (convert into metric cards)
       - Lists and bullet points (transform into card grids)
       - Important statements and quotes (use quote-box styling)
       - All sections and subsections
       - Citations like [1], [2], [3] in the text
       - The ## References section at the end (if present)
    
    2. **Transform to Rich HTML - NO EXCEPTIONS**: 
       
       **EXAMPLE TRANSFORMATION:**
       
       ❌ WRONG - Don't do this:
       ```html
       <h2>Executive Summary</h2>
       <p>This is the summary...</p>
       ```
       
       ✅ CORRECT - Do this:
       ```html
       <section>
           <h2>Executive Summary</h2>
           <div class="insight-card">
               <h3>Vision</h3>
               <p>Clear articulation of the core vision...</p>
           </div>
           <div class="highlight-box">
               <strong>Core Innovation:</strong> What makes this unique...
           </div>
       </section>
       ```
       
       **For Citations:**
       ❌ WRONG: Plain text "[1]" without links
       ✅ CORRECT: <sup><a href="#ref1">[1]</a></sup>
       
       ❌ WRONG: Ignoring the References section
       ✅ CORRECT: Always include a styled References section at the end with proper anchors
       
       **For Lists:**
       ❌ WRONG: Plain `<ul><li>` lists
       ✅ CORRECT: Transform to grid of insight cards or use styled lists with colored markers
       
       **For Metrics:**
       ❌ WRONG: Numbers in paragraphs
       ✅ CORRECT: Extract ALL numbers and create metric cards in the hero section
       
       - Hero section MUST include metric-grid with 3-5 key metrics
       - Use insight-card for key features/points (NO plain paragraphs)
       - Use highlight-box for critical information (e.g., core innovation)
       - Use quote-box for important statements
       - Transform main lists into card-based grids where possible
       - Structure content in logical sections with <section> tags
       - ALWAYS include a References section with proper styling
    
    3. **Apply Color Scheme**: 
       - Select the most appropriate color scheme based on content
       - Include the FULL CSS from the html_template.py structure
       - Replace ALL color variables in CSS with actual hex values
       - Make gradients and effects use the selected colors
       - The CSS should be COMPLETE and WORKING
       - TEST the colors by imagining the output
    
    4. **Make it Beautiful and Distinct - THIS IS CRITICAL**:
       - Use cards, grids, and visual elements THROUGHOUT
       - Add proper spacing and typography
       - Include hover effects and animations
       - Make it responsive for mobile
       - Use proper semantic HTML5 elements
       - Each major section should have visual interest
       - NO long blocks of plain text
    
    5. **Content Organization**:
       - Identify report type (product/research/business)
       - Use appropriate structure template
       - Extract and present key metrics prominently in hero
       - Make important information stand out with cards
       - Organize content in a logical flow
       - Transform 80% of content into card-based layouts
    
    **OUTPUT REQUIREMENTS:**
    - Generate ONLY the HTML report content - no comments, explanations, or meta-commentary
    - Do NOT include any text about creating the report or following instructions
    - Do NOT add any agent-generated commentary or process descriptions
    - Output should be clean, professional HTML document only
    - Start directly with the HTML document structure
    - End with the closing HTML tags
    
    **OUTPUT:**
    Generate a complete, standalone HTML document that:
    - Is visually distinct and attractive (NOT just markdown with CSS)
    - Has rich structure with cards, grids, and visual elements
    - Uses the selected color scheme throughout
    - Is fully responsive
    - Contains NO buttons or interactive elements
    - Uses high-contrast text for readability
    - Is ready to be saved as an HTML file and opened in a browser
    
    Create a beautiful, structured HTML report that transforms the markdown content into an engaging visual document.
    """,
    output_key="brainstorming_html",
    after_agent_callback=[store_reports_callback]
)

# --- Main Brainstorming Agent ---
brainstorming_agent = SequentialAgent(
    name="brainstorming_agent",
    description="""
        Comprehensive brainstorming agent that transforms raw ideas into polished reports.
        
        1. Composes a detailed markdown report
        2. Converts to HTML with color scheme selection
        3. Returns both formats
    """,
    sub_agents=[
        markdown_report_composer,
        html_report_composer,
    ]
)
