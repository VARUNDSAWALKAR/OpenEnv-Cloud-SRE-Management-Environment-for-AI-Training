from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from openenv.core.env_server import Action, Observation, State


# ===== SYSTEM METRICS MODEL =====
class SystemMetrics(BaseModel):
    """Current cloud infrastructure metrics."""
    cpu_loads: List[float] = Field(default_factory=list)        # CPU % per server
    latencies: List[float] = Field(default_factory=list)        # Response time (ms)
    error_rates: List[float] = Field(default_factory=list)      # Error % per server
    request_queue: List[int] = Field(default_factory=list)      # Pending requests
    server_status: List[str] = Field(default_factory=list)      # health status


# ===== ACTION MODEL =====
class SREAction(Action):
    """Actions the AI agent can take."""
    action_type: str = Field(
        ..., 
        description="redistribute_traffic|scale_up|throttle|migrate|noop"
    )
    target_server: Optional[int] = Field(default=None, description="Server ID (if applicable)")
    parameters: Dict[str, float] = Field(default_factory=dict, description="Action parameters")


# ===== OBSERVATION MODEL =====
class SREObservation(Observation):
    """What the agent observes from the environment."""
    # done: bool and reward: Optional[float] inherited from Observation
    
    # System state
    metrics: SystemMetrics = Field(default_factory=SystemMetrics)
    timestamp: float = Field(default=0.0, description="Current step number")
    
    # Alerts & diagnostics
    alerts: List[str] = Field(default_factory=list, description="Problem descriptions")
    diagnosis: str = Field(default="normal", description="Problem category")
    
    # Recent history
    cpu_history: Dict[int, List[float]] = Field(default_factory=dict, description="CPU readings per server")
    action_history: List[str] = Field(default_factory=list, description="Recent actions taken")
    
    # Metadata
    episode_summary: str = Field(default="", description="Human-readable status")


# ===== STATE MODEL =====
class SREState(State):
    """Episode state metadata."""
    # episode_id: Optional[str] and step_count: int inherited from State
    
    num_servers: int = Field(default=4)
    incoming_traffic: float = Field(default=100.0, description="Requests/sec")
    cascade_risk: float = Field(default=0.0, description="0.0 to 1.0")
    total_errors_so_far: int = Field(default=0)
    total_requests_handled: int = Field(default=0)