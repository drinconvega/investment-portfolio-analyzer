import os

MYINVESTOR_MODE = os.getenv("MYINVESTOR_MODE", "mock")
MCP_API_KEY = os.getenv("MCP_API_KEY", "")
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "anthropic")
ARTIFACT_DIR = os.getenv("ARTIFACT_DIR", ".artifact")
