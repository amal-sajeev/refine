import json
from google.adk.agents import SequentialAgent, LlmAgent
from google.adk.models import Gemini
from google.genai import types as genai_types
from google.adk.agents.callback_context import CallbackContext

from .tools.mongoupload import update_project_report, create_blank_project
from .sub_agents.brainstorming_report import brainstorming_agent
from .config import config

# ----------------------------------------------------------------------
# Storage Callback Functions
# ----------------------------------------------------------------------
def store_brainstorming_report(callback_context: CallbackContext):
    """Store brainstorming report after brainstorming_agent completes"""
    try:
        client_id = callback_context.state.get('client_id')
        client_id = client_id.replace('"','')
        brainstorming_report = callback_context.state.get('brainstorming_agent')
        brainstorming_report_html_inline = callback_context.state.get('brainstorming_html')
        print("-"*100)
        print(brainstorming_report_html_inline)
        print("-"*100)
        if client_id and brainstorming_report:
            update_project_report(
                client_id=client_id, 
                report_raw=brainstorming_report,
                report_html=brainstorming_report_html_inline,
                report_type="brainstorming_report"
            )
            print(f"Brainstorming report stored successfully for client {client_id}")
        else:
            print(f"Failed to store brainstorming report - client_id: {client_id}, report exists: {bool(brainstorming_report)}")
    except Exception as e:
        print(f"Error storing brainstorming report: {e}")

def extract_client_id(callback_context: CallbackContext):
    """Extract and store client_id from initial input for use by storage callbacks"""
    try:
        # Get the original input and extract client_id
        input_data = callback_context.input_data
        if isinstance(input_data, dict) and 'client_id' in input_data:
            callback_context.state['client_id'] = input_data['client_id']
        elif isinstance(input_data, str):
            # Try to parse as JSON if it's a string
            try:
                parsed = json.loads(input_data)
                if 'client_id' in parsed:
                    callback_context.state['client_id'] = parsed['client_id']
            except:
                # If not JSON, try to extract client_id from text
                pass
        
        print(f"Client ID extracted: {callback_context.state.get('client_id')}")
    except Exception as e:
        print(f"Error extracting client_id: {e}")

# ----------------------------------------------------------------------
# Note: brainstorming_agent is a SequentialAgent and doesn't support 
# output_key or after_agent_callback directly. Storage is handled via
# the final agent in the pipeline.
# ----------------------------------------------------------------------

# ----------------------------------------------------------------------
# Input Analyzer for Brainstorming
# ----------------------------------------------------------------------
input_analyzer = LlmAgent(
    name="input_analyzer",
    model=config.worker_model,
    description="Analyzes brainstorming ideas and extracts project information.",
    instruction="""
        Analyze the user input containing brainstorming ideas and extract relevant information.
        
        Output ONLY a JSON object:
        {
            "processed": true,
            "input_summary": "Brief summary of the brainstorming ideas and concepts"
        }
    """,
    output_key="input_analysis",
    after_agent_callback=[extract_client_id]
)

# ----------------------------------------------------------------------
# Idea Processor for Brainstorming
# ----------------------------------------------------------------------
idea_processor = LlmAgent(
    name="idea_processor",
    model=config.worker_model,
    description="Processes brainstorming ideas and organizes them into a structured format.",
    instruction="""
        Based on the user's brainstorming input, create a JSON object that structures the ideas.
        
        Output ONLY a valid JSON object in the following format. Do not include any extra text or commentary.
        {
            "ideas": [
                {
                    "idea_description": "Short description of the idea",
                    "concept_type": "product / research_project / business_plan",
                    "core_concept": "The main idea or innovation",
                    "potential_applications": ["List of potential applications"]
                }
            ],
            "overall_theme": "The overarching theme connecting these ideas",
            "primary_focus": "product / research_project / business_plan (primary classification)"
        }
        
        Analyze the ideas and classify them. Extract core concepts and potential applications.
    """,
    output_key="brainstorming_input"
)

# ----------------------------------------------------------------------
# Project Creator Agent
# ----------------------------------------------------------------------
project_creator = LlmAgent(
    name="project_creator",
    model=config.worker_model,
    description="Creates a blank MongoDB project document using the provided client ID.",
    instruction="""
        You will receive input that contains a client_id. Extract the client_id and use the create_blank_project tool to create a new blank project document in MongoDB.
        
        After successfully creating the project, respond with just the client_id as a string and nothing else.
    """,
    tools=[create_blank_project],
    output_key="client_id"
)

# ----------------------------------------------------------------------
# Main Brainstorming Agent Pipeline
# ----------------------------------------------------------------------
brainstorming_pipeline = SequentialAgent(
    name="brainstorming_pipeline",
    description="""
        Runs a brainstorming pipeline that transforms ideas into comprehensive reports:
        
        1. Analyze user input and extract brainstorming concepts
        2. Create blank project document in MongoDB using client_id
        3. Process ideas into structured format
        4. Brainstorming Agent → Generates markdown and HTML reports
        5. Auto-stored to brainstorming_report via callback
        
        The brainstorming agent has an after_agent_callback that automatically stores 
        its reports to MongoDB using the client_id extracted from the initial input.
    """,
    sub_agents=[
        input_analyzer,                    # Analyze input + extract client_id
        project_creator,                    # Create blank project in MongoDB
        idea_processor,                     # Process ideas into structured format
        brainstorming_agent,                # Execute brainstorming + generate reports + auto-store
    ]
)

root_agent = brainstorming_pipeline