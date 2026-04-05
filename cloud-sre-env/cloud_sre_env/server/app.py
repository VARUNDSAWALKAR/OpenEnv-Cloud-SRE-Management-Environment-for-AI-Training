from openenv.core.env_server import create_fastapi_app
from .environment import SREEnvironment

# Create FastAPI app with all endpoints
app = create_fastapi_app(SREEnvironment)