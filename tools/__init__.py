import os

from tools.models import MyInvestorTool


def get_myinvestor_tool() -> MyInvestorTool:
    mode = os.getenv("MYINVESTOR_MODE", "mock")
    if mode == "mcp":
        from tools.myinvestor_mcp import MyInvestorMCP
        return MyInvestorMCP()
    else:
        from tools.myinvestor_mock import MyInvestorMock
        return MyInvestorMock()
