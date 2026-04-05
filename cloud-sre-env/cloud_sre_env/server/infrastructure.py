import numpy as np
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Server:
    """Single server in the cloud infrastructure."""
    id: int
    capacity: float = 100.0  # Max CPU %
    cpu_load: float = 0.0
    requests: int = 0
    errors: int = 0
    status: str = "healthy"  # healthy, warning, critical, failed
    latency: float = 50.0    # Base latency (ms)


class CloudSimulation:
    """Simulates a real cloud infrastructure with traffic dynamics."""
    
    def __init__(self, num_servers: int = 4):
        self.servers = [Server(id=i) for i in range(num_servers)]
        self.incoming_traffic = 100.0  # req/sec baseline
        self.step_count = 0
        self.episode_errors = 0
        self.episode_requests = 0
        self.cpu_history = {i: [] for i in range(num_servers)}
        
    def simulate_step(self, action=None):
        """
        One simulation step:
        1. Apply action
        2. Generate traffic
        3. Distribute load
        4. Calculate failures
        5. Update metrics
        """
        
        # Apply SRE action
        if action:
            self._apply_action(action)
        
        # Traffic model: 15% chance of spike
        if np.random.random() < 0.15:
            traffic = self.incoming_traffic * np.random.uniform(1.5, 3.0)
        else:
            traffic = self.incoming_traffic * np.random.uniform(0.8, 1.2)
        
        # Distribute requests
        self._distribute_traffic(traffic)
        
        # CPU dynamics: exponential smoothing
        for server in self.servers:
            base_cpu = (server.requests / server.capacity) * 100
            server.cpu_load = 0.7 * server.cpu_load + 0.3 * base_cpu
            server.latency = 50 + (server.cpu_load / 100) * 500
            
            # Errors increase with CPU
            error_prob = min(0.5, server.cpu_load / 200)
            server.errors = int(server.requests * error_prob)
            self.episode_errors += server.errors
            self.episode_requests += server.requests
            
            # Store history
            self.cpu_history[server.id].append(server.cpu_load)
            if len(self.cpu_history[server.id]) > 10:
                self.cpu_history[server.id].pop(0)
        
        # Update server status
        self._update_server_status()
        self.step_count += 1
    
    def _apply_action(self, action):
        """Execute SRE action."""
        if action.action_type == "redistribute_traffic":
            # Move 20% of traffic from overloaded to healthy servers
            overloaded = [s for s in self.servers if s.cpu_load > 80]
            healthy = [s for s in self.servers if s.cpu_load < 50]
            
            if overloaded and healthy:
                for overloaded_server in overloaded:
                    transfer = int(overloaded_server.requests * 0.2)
                    overloaded_server.requests -= transfer
                    for healthy_server in healthy:
                        healthy_server.requests += transfer // len(healthy)
        
        elif action.action_type == "scale_up":
            # Add a new server
            new_id = len(self.servers)
            new_server = Server(id=new_id)
            self.servers.append(new_server)
            self.cpu_history[new_id] = []
        
        elif action.action_type == "throttle":
            # Drop 10-20% of requests
            drop_rate = np.random.uniform(0.1, 0.2)
            for server in self.servers:
                server.requests = int(server.requests * (1 - drop_rate))
        
        elif action.action_type == "migrate":
            # Move workload from highest-load to new server
            if len(self.servers) > 1:
                highest_load_server = max(self.servers, key=lambda s: s.cpu_load)
                lowest_load_server = min(self.servers, key=lambda s: s.cpu_load)
                
                transfer = int(highest_load_server.requests * 0.5)
                highest_load_server.requests -= transfer
                lowest_load_server.requests += transfer
    
    def _distribute_traffic(self, total_requests: float):
        """Distribute incoming requests across servers."""
        total_capacity = sum(s.capacity for s in self.servers)
        
        for server in self.servers:
            weight = server.capacity / total_capacity
            base_requests = int(total_requests * weight)
            # Add some randomness
            server.requests = int(base_requests * np.random.uniform(0.8, 1.2))
    
    def _update_server_status(self):
        """Update health status based on CPU load."""
        for server in self.servers:
            if server.cpu_load > 95:
                server.status = "critical"
            elif server.cpu_load > 80:
                server.status = "warning"
            elif server.cpu_load > 50:
                server.status = "healthy"
            else:
                server.status = "healthy"
    
    def get_metrics(self):
        """Export current system metrics."""
        from ..models import SystemMetrics
        
        return SystemMetrics(
            cpu_loads=[s.cpu_load for s in self.servers],
            latencies=[s.latency for s in self.servers],
            error_rates=[s.errors / max(1, s.requests) if s.requests > 0 else 0.0 for s in self.servers],
            request_queue=[s.requests for s in self.servers],
            server_status=[s.status for s in self.servers],
        )