from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.genai import types as genai_types
from google.adk.models import Gemini
from dataclasses import dataclass

@dataclass
class ThinkerConfiguration:
    """Configuration for thinker agent models and parameters.
    
    Attributes:
        research_model: Model for conducting research and web search.
        summary_model: Model for generating quality summaries.
    """
    
    research_model = Gemini(
        model="gemini-2.5-flash",
        retry_options=genai_types.HttpRetryOptions(
            initial_delay=2,
            attempts=3
        )
    )
    summary_model = LiteLlm(model="openai/gpt-5-mini")
    run_config = RunConfig(
        streaming_mode=StreamingMode.SSE
    )


config = ThinkerConfiguration()

