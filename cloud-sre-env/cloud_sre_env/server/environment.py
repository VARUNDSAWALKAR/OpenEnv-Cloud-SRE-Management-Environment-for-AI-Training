import uuid
import numpy as np
from openenv.core.env_server import Environment

from ..models import SREAction, SREObservation, SREState, SystemMetrics
from .infrastructure import CloudSimulation
from .simulation.monitoring import Monitor


class SREEnvironment(Environment):
    """Cloud SRE Management Environment."""
    
    SUPPORTS_CONCURRENT_SESSIONS = True
    
    def __init__(self):
        self.sim = CloudSimulation(num_servers=4)
        self.monitor = Monitor()
        self._state = SREState()
        self.max_steps = 50
        self.reward_history = []
    
    def reset(self, seed=None, episode_id=None, **kwargs) -> SREObservation:
        """Start a new episode."""
        self.sim = CloudSimulation(num_servers=4)
        self.monitor = Monitor()
        self._state = SREState(
            episode_id=episode_id or str(uuid.uuid4()),
            step_count=0,
            num_servers=4,
            incoming_traffic=100.0,
            cascade_risk=0.0,
            total_errors_so_far=0,
            total_requests_handled=0,
        )
        self.reward_history = []
        
        # First simulation step
        self.sim.simulate_step(action=None)
        
        return self._make_observation(reward=None, done=False)
    
    def step(self, action: SREAction, timeout_s=None, **kwargs) -> SREObservation:
        """Take one action."""
        # Apply action and simulate
        self.sim.simulate_step(action=action)
        self._state.step_count += 1
        
        # Get current state
        metrics = self.sim.get_metrics()
        diagnosis = self.monitor.diagnose(metrics)
        
        # Compute multi-signal reward
        reward = self._compute_reward(metrics, diagnosis, action)
        self.reward_history.append(reward)
        
        # Check if episode is done
        done = self._state.step_count >= self.max_steps or \
               all(status == "failed" for status in metrics.server_status)
        
        return self._make_observation(reward=reward, done=done)
    
    def _compute_reward(self, metrics, diagnosis: str, action: SREAction) -> float:
        """Multi-signal reward."""
        reward = 0.0
        
        # 1. Stability: minimize errors
        if self.sim.episode_requests > 0:
            error_rate = self.sim.episode_errors / self.sim.episode_requests
            reward -= error_rate * 10
        
        # 2. Efficiency: reward for balanced CPU
        cpu_variance = np.var(metrics.cpu_loads) if metrics.cpu_loads else 0
        reward -= cpu_variance / 100
        
        # 3. Decision quality: reward correct action
        if diagnosis == "normal" and action.action_type == "noop":
            reward += 2.0
        elif diagnosis == "load_imbalance" and action.action_type == "redistribute_traffic":
            reward += 2.0
        elif diagnosis == "traffic_spike" and action.action_type in ["scale_up", "throttle"]:
            reward += 2.0
        elif diagnosis == "cascading_failure" and action.action_type in ["migrate", "throttle"]:
            reward += 3.0
        else:
            if action.action_type != "noop":
                reward -= 0.5
        
        return float(reward)
    
    def _make_observation(self, reward, done) -> SREObservation:
        """Create observation from current state."""
        metrics = self.sim.get_metrics()
        diagnosis = self.monitor.diagnose(metrics)
        alerts = self.monitor.generate_alerts(metrics, diagnosis)
        
        return SREObservation(
            done=done,
            reward=reward,
            metrics=metrics,
            timestamp=float(self._state.step_count),
            alerts=alerts,
            diagnosis=diagnosis,
            cpu_history=self.sim.cpu_history,
            action_history=[],
            episode_summary=f"Step {self._state.step_count}: {diagnosis} | Errors: {self.sim.episode_errors}",
        )
    
    @property
    def state(self) -> SREState:
        """Get episode state."""
        return self._state