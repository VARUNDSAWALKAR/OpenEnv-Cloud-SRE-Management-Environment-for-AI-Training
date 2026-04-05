"""Quick local test without OpenEnv server."""

import sys
sys.path.insert(0, '.')

from cloud_sre_env.server.environment import SREEnvironment
from cloud_sre_env.models import SREAction

# Create environment
env = SREEnvironment()

# Test reset
print("=== RESET ===")
obs = env.reset()
print(f"Diagnosis: {obs.diagnosis}")
print(f"CPU Loads: {obs.metrics.cpu_loads}")
print(f"Server Status: {obs.metrics.server_status}")
print()

# Test a few steps
print("=== STEP 1: Scale Up ===")
action = SREAction(action_type="scale_up", target_server=None, parameters={})
obs = env.step(action)
print(f"Reward: {obs.reward}")
print(f"Num Servers: {len(obs.metrics.cpu_loads)}")
print(f"CPU Loads: {obs.metrics.cpu_loads}")
print()

print("=== STEP 2: Redistribute ===")
action = SREAction(action_type="redistribute_traffic", target_server=None, parameters={})
obs = env.step(action)
print(f"Reward: {obs.reward}")
print(f"Diagnosis: {obs.diagnosis}")
print(f"CPU Variance: {__import__('numpy').var(obs.metrics.cpu_loads):.1f}")
print()

print("✓ Local test passed!")