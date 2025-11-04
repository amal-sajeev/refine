"""Thinker Agent - Simple research agent that performs deep research and returns quality summaries with citations."""

import datetime
import logging
import re
from google.adk.agents import SequentialAgent, LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import google_search
from google.genai import types as genai_types

from .config import config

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
    elif any(x in domain_lower for x in ['arxiv.org', 'pubmed', 'scholar', 'researchgate']):
        return "Academic"
    elif any(x in url_lower for x in ['about', 'company', 'leadership', 'team']):
        return "Company Official"
    else:
        return "Industry/Other"

def citation_replacement_callback(
    callback_context: CallbackContext,
) -> genai_types.Content:
    """Replaces citation tags in a summary with Wikipedia-style numbered references."""
    summary = callback_context.state.get("research_summary", "")
    sources = callback_context.state.get("sources", {})

    # Assign each short_id a numeric index
    short_id_to_index = {}
    for idx, short_id in enumerate(sorted(sources.keys()), start=1):
        short_id_to_index[short_id] = idx

    # Replace <cite> tags with numbered reference links
    def tag_replacer(match: re.Match) -> str:
        short_id = match.group(1)
        if short_id not in short_id_to_index:
            logging.warning(f"Invalid citation tag found and removed: {match.group(0)}")
            return ""
        index = short_id_to_index[short_id]
        return f"[<a href=\"#ref{index}\">{index}</a>]"

    processed_summary = re.sub(
        r'<cite\s+source\s*=\s*["\']?\s*(src-\d+)\s*["\']?\s*/?>',
        tag_replacer,
        summary,
    )
    processed_summary = re.sub(r"\s+([.,;:])", r"\1", processed_summary)

    # Build a References section with anchors
    references = "\n\n## References\n\n"
    for short_id, idx in sorted(short_id_to_index.items(), key=lambda x: x[1]):
        source_info = sources[short_id]
        references += (
            f"[{idx}] <a href=\"{source_info['url']}\" id=\"ref{idx}\">{source_info['title']}</a>"
            f"\n\n"
        )

    processed_summary += references
    callback_context.state["research_summary"] = processed_summary
    return genai_types.Content(parts=[genai_types.Part(text=processed_summary)])

# --- Research Agent ---
research_agent = LlmAgent(
    model=config.research_model,
    name="research_agent",
    description="Conducts deep research on a topic using web search and gathers comprehensive information.",
    instruction="""
    You are an expert researcher. Your task is to conduct thorough, comprehensive research on the user's query.
    
    **INPUT:** A simple text query or question
    **OUTPUT:** Research findings and notes
    
    **RESEARCH PROCESS:**
    
    1. **Understand the Query**: Analyze what the user is asking for. Break down the query into key aspects and subtopics.
    
    2. **Conduct Systematic Research**: 
       - Use web search to gather information from multiple authoritative sources
       - Search for different angles and perspectives on the topic
       - Look for recent developments, historical context, expert opinions, and data
       - Seek out primary sources, academic papers, industry reports, and credible news articles
    
    3. **Information Gathering Strategy**:
       - Start with broad searches to understand the topic landscape
       - Narrow down to specific aspects mentioned in the query
       - Search for related concepts, comparisons, and different viewpoints
       - Look for statistics, studies, and quantitative data
       - Find expert opinions and authoritative sources
    
    4. **Citation Requirements**:
       - When referencing any external source, use the citation format: `<cite source="src-ID_NUMBER" />`
       - DO NOT use manual numbered citations like [1], [2], [3]
       - ALWAYS cite factual claims, statistics, data, quotes, and specific information
       - Example: "According to recent studies<cite source="src-1" />, the market has grown significantly<cite source="src-2" />."
    
    5. **Research Quality Standards**:
       - Prioritize authoritative and credible sources
       - Cross-reference information when possible
       - Note dates and recency of information
       - Identify any conflicting information or viewpoints
       - Gather diverse perspectives
       - Focus on verifiable facts and data
    
    6. **Organize Findings**:
       - Structure your research notes logically
       - Group related information together
       - Highlight key insights and important facts
       - Note any uncertainties or areas needing more research
    
    **OUTPUT FORMAT:**
    Provide your research findings in a clear, organized format that includes:
    - Key facts and information discovered
    - Statistics and data points with citations
    - Multiple perspectives and viewpoints
    - Recent developments or trends
    - Important context and background
    - Areas of consensus and areas of debate
    
    Make sure to use proper citations throughout your research notes.
    
    **IMPORTANT:**
    - Conduct MULTIPLE searches from different angles
    - Be thorough and comprehensive
    - Always cite your sources using the <cite> tag format
    - Gather information that will enable creating a high-quality summary
    
    Now conduct deep research on the user's query.
    """,
    output_key="research_findings",
    tools=[google_search],
    after_agent_callback=[collect_research_sources_callback]
)

# --- Summary Composer Agent ---
summary_composer = LlmAgent(
    model=config.summary_model,
    name="summary_composer",
    description="Creates a high-quality, comprehensive summary with proper citations from research findings.",
    instruction="""
    You are an expert at creating clear, comprehensive, and well-cited summaries.
    
    **INPUT:** Research findings from comprehensive web research
    **OUTPUT:** A high-quality summary with proper citations
    
    **SUMMARY QUALITY STANDARDS:**
    
    1. **Comprehensiveness**: Cover all important aspects of the research findings
    2. **Clarity**: Write in clear, accessible language
    3. **Organization**: Structure the summary logically with clear sections
    4. **Citations**: Every factual claim, statistic, or data point must be cited
    5. **Accuracy**: Ensure all information is accurately represented
    6. **Balance**: Present multiple perspectives when they exist
    
    **SUMMARY STRUCTURE:**
    
    # [Clear, Descriptive Title Based on the Query]
    
    ## Overview
    A brief overview of the topic and what the summary covers (2-3 sentences).
    
    ## Key Findings
    
    Organize the main findings into logical sections with subsections as needed:
    
    ### [Section 1: Main Topic Aspect]
    - Key information and insights with citations
    - Supporting data and statistics with citations
    - Important context
    
    ### [Section 2: Another Aspect]
    - Related findings
    - Different perspectives or viewpoints
    - Relevant details
    
    Continue with additional sections as needed based on the research.
    
    ## Conclusions
    - Summary of the most important insights
    - Key takeaways
    - Any notable patterns or trends identified
    
    **CITATION REQUIREMENTS:**
    
    - Use the citation format: `<cite source="src-ID_NUMBER" />` 
    - DO NOT manually create numbered citations like [1], [2], [3]
    - DO NOT manually create a References section - it will be generated automatically
    - Cite ALL factual claims, statistics, data, quotes, and external information
    - Example usage: "The market size is estimated at $50 billion<cite source="src-1" />, with growth rates increasing<cite source="src-2" />."
    
    **WRITING GUIDELINES:**
    
    - Write in a clear, professional tone
    - Use markdown formatting (headers, lists, emphasis, etc.)
    - Make the summary engaging and informative
    - Ensure smooth flow between sections
    - Highlight the most important information
    - Use proper paragraph structure
    
    **IMPORTANT NOTES:**
    
    - Base your summary on the research findings provided
    - Maintain all citations from the research findings
    - Organize information logically for easy reading
    - Focus on quality and accuracy
    - Do NOT include meta-commentary about the research process
    - Start directly with the title and content
    - End before the References section (it will be added automatically)
    
    Create a comprehensive, well-cited summary from the research findings.
    """,
    output_key="research_summary",
    after_agent_callback=[citation_replacement_callback]
)

# --- Main Thinker Agent ---
thinker_agent = SequentialAgent(
    name="thinker_agent",
    description="""
        A simple research agent that performs deep research and returns quality summaries with citations.
        
        Process:
        1. Research Agent → Conducts comprehensive web research on the query
        2. Summary Composer → Creates a quality summary with proper citations
        
        Input: Simple text query
        Output: Comprehensive summary with citations
    """,
    sub_agents=[
        research_agent,
        summary_composer,
    ]
)

