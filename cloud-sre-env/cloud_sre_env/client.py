from openenv.core.env_client import EnvClient
from openenv.core.client_types import StepResult
from .models import SREAction, SREObservation, SREState


class CloudSREEnv(EnvClient[SREAction, SREObservation, SREState]):
    """Client for Cloud SRE Environment."""
    
    def _step_payload(self, action: SREAction) -> dict:
        """Convert action to payload."""
        return {
            "action_type": action.action_type,
            "target_server": action.target_server,
            "parameters": action.parameters,
        }
    
    def _parse_result(self, payload: dict) -> StepResult:
        """Parse environment response."""
        obs_data = payload.get("observation", {})
        metrics_data = obs_data.get("metrics", {})
        
        return StepResult(
            observation=SREObservation(
                done=payload.get("done", False),
                reward=payload.get("reward"),
                metrics={
                    "cpu_loads": metrics_data.get("cpu_loads", []),
                    "latencies": metrics_data.get("latencies", []),
                    "error_rates": metrics_data.get("error_rates", []),
                    "request_queue": metrics_data.get("request_queue", []),
                    "server_status": metrics_data.get("server_status", []),
                },
                timestamp=obs_data.get("timestamp", 0),
                alerts=obs_data.get("alerts", []),
                diagnosis=obs_data.get("diagnosis", ""),
                cpu_history={},
                action_history=obs_data.get("action_history", []),
                episode_summary=obs_data.get("episode_summary", ""),
            ),
            reward=payload.get("reward"),
            done=payload.get("done", False),
        )
    
    def _parse_state(self, payload: dict) -> SREState:
        """Parse state response."""
        return SREState(
            episode_id=payload.get("episode_id"),
            step_count=payload.get("step_count", 0),
            num_servers=payload.get("num_servers", 4),
            incoming_traffic=payload.get("incoming_traffic", 100),
            cascade_risk=payload.get("cascade_risk", 0.0),
            total_errors_so_far=payload.get("total_errors_so_far", 0),
            total_requests_handled=payload.get("total_requests_handled", 0),
        )