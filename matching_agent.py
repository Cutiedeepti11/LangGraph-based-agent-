from typing import TypedDict, List, Dict, Any, Annotated
import operator
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

# ==========================================
# 1. Agent State Design
# ==========================================
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    job_description: str
    requirements: Dict[str, List[str]] # e.g., {"must_have": [], "nice_to_have": []}
    candidate_pool: List[Dict[str, Any]] # Top 100 from RAG
    shortlist: List[Dict[str, Any]] # Top 10
    rankings: List[Dict[str, Any]] # Final ranked list with reasoning
    report: str
    feedback: str # Mid-conversation adjustments

# ==========================================
# 2. Tools & Capabilities
# ==========================================
def extract_requirements(jd: str) -> dict:
    """Parses JD into must-haves and nice-to-haves."""
    # LLM call to extract features goes here
    pass

def compare_candidates(candidate_ids: list) -> str:
    """Head-to-head comparison of candidates."""
    # LLM analyzes candidate strengths/weaknesses
    pass

def generate_interview_questions(candidate_id: str) -> list:
    """Creates screening questions based on resume gaps."""
    pass

def rag_search_tool(requirements: dict) -> list:
    """Searches vector DB for top 100 resumes matching requirements."""
    pass

# ==========================================
# 3. Graph Nodes (Workflow Steps)
# ==========================================
def parse_jd_node(state: AgentState):
    # Extract JD from messages and update state
    jd = state["messages"][-1].content
    return {"job_description": jd}

def extract_req_node(state: AgentState):
    reqs = extract_requirements(state["job_description"])
    return {"requirements": reqs}

def search_resumes_node(state: AgentState):
    # Initial Screen: Top 100 down to Top 10
    pool = rag_search_tool(state["requirements"])
    # Implementation logic to slice to top 10 for shortlist
    return {"candidate_pool": pool, "shortlist": pool[:10]}

def rank_candidates_node(state: AgentState):
    # Deep analysis of Top 10
    # LLM ranks candidates and adds explainability/reasoning
    rankings = [{"id": "c1", "score": 95, "reasoning": "Strong React skills..."}] 
    return {"rankings": rankings}

def generate_report_node(state: AgentState):
    # Highlight strengths, gaps, and improvements
    report = "### Candidate Match Report\n..."
    return {"report": report, "messages": [AIMessage(content=report)]}

def human_feedback_node(state: AgentState):
    # Captures user feedback from the chat interface
    last_message = state["messages"][-1].content
    return {"feedback": last_message}

def routing_logic(state: AgentState):
    """Determines where to go based on user feedback."""
    feedback = state.get("feedback", "").lower()
    if "update requirements" in feedback or "change" in feedback:
        return "Extract_Requirements"
    elif "compare" in feedback or "why" in feedback:
        return "Rank_Candidates"
    elif "satisfied" in feedback or "done" in feedback:
        return END
    return "Human_Feedback_Loop" # Wait for next input

# ==========================================
# 4. Graph Construction
# ==========================================
workflow = StateGraph(AgentState)

workflow.add_node("Parse_JD", parse_jd_node)
workflow.add_node("Extract_Requirements", extract_req_node)
workflow.add_node("Search_Resumes", search_resumes_node)
workflow.add_node("Rank_Candidates", rank_candidates_node)
workflow.add_node("Generate_Report", generate_report_node)
workflow.add_node("Human_Feedback_Loop", human_feedback_node)

workflow.set_entry_point("Parse_JD")
workflow.add_edge("Parse_JD", "Extract_Requirements")
workflow.add_edge("Extract_Requirements", "Search_Resumes")
workflow.add_edge("Search_Resumes", "Rank_Candidates")
workflow.add_edge("Rank_Candidates", "Generate_Report")
workflow.add_edge("Generate_Report", "Human_Feedback_Loop")

# Add conditional edges for the refinement loop
workflow.add_conditional_edges(
    "Human_Feedback_Loop",
    routing_logic
)

# Compile graph
matching_agent = workflow.compile()