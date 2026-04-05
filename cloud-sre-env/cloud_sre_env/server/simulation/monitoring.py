import numpy as np
from typing import List


class Monitor:
    """Detects problems and provides diagnostics."""
    
    def __init__(self, history_size: int = 10):
        self.history_size = history_size
        self.cpu_history = {}
        self.alerts = []
    
    def diagnose(self, metrics) -> str:
        """Detect and categorize the problem."""
        diagnosis = "normal"
        
        if not metrics.cpu_loads:
            return diagnosis
        
        max_cpu = max(metrics.cpu_loads)
        avg_cpu = np.mean(metrics.cpu_loads)
        cpu_variance = np.var(metrics.cpu_loads)
        
        # Load imbalance: high variance, some servers hot
        if cpu_variance > 400 and max_cpu > 80:
            diagnosis = "load_imbalance"
        
        # Traffic spike: all servers hot
        elif avg_cpu > 85:
            diagnosis = "traffic_spike"
        
        # Cascading failure: rapid degradation
        elif any(status == "critical" for status in metrics.server_status):
            diagnosis = "cascading_failure"
        
        return diagnosis
    
    def generate_alerts(self, metrics, diagnosis: str) -> List[str]:
        """Generate human-readable alerts."""
        alerts = []
        
        if diagnosis == "normal":
            alerts.append("System operating normally")
        
        elif diagnosis == "load_imbalance":
            max_idx = np.argmax(metrics.cpu_loads)
            alerts.append(f"Server {max_idx} overloaded ({metrics.cpu_loads[max_idx]:.1f}%)")
            alerts.append("Other servers underutilized — rebalance traffic")
        
        elif diagnosis == "traffic_spike":
            avg_cpu = np.mean(metrics.cpu_loads)
            alerts.append(f"Incoming traffic spike: avg CPU {avg_cpu:.1f}%")
            alerts.append("Consider rate limiting or scaling up")
        
        elif diagnosis == "cascading_failure":
            alerts.append("CRITICAL: Cascading failure detected")
            alerts.append("Immediate action required: migrate workload or throttle")
        
        return alerts