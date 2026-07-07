import json
import os
import re
from typing import List, Optional

import httpx

from tools.models import MyInvestorTool, FundSummary, FundDetails, ComparisonResult, FundComparison, AssetAllocation

MCP_URL = os.getenv("MCP_URL", "https://mcp.myinvestor.es/mcp")


class MyInvestorMCP(MyInvestorTool):
    """Cliente para el MCP de MyInvestor.

    El servidor MCP devuelve texto (diseñado para consumo por IA).
    Esta clase parsea el texto para extraer datos estructurados.
    Para uso programático robusto, usar MyInvestorMock.
    """

    def __init__(self, url: Optional[str] = None):
        self.url = url or MCP_URL
        self._req_id = 0
        self._initialized = False

    def _call(self, method: str, params: dict = None) -> dict:
        self._req_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": self._req_id,
            "method": method,
            "params": params or {},
        }
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        with httpx.Client(timeout=30.0) as client:
            r = client.post(self.url, json=payload, headers=headers)
            r.raise_for_status()
            return self._parse_sse(r.text)

    @staticmethod
    def _parse_sse(text: str) -> dict:
        for line in text.split("\n"):
            if line.startswith("data: "):
                return json.loads(line[6:])
        return {}

    def _ensure_initialized(self):
        if self._initialized:
            return
        result = self._call("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "portfolio-analyzer", "version": "0.1.0"},
        })
        if "error" in result:
            raise RuntimeError(f"MCP initialize failed: {result['error']}")
        self._call("notifications/initialized")
        self._initialized = True

    def _call_tool(self, name: str, arguments: dict) -> str:
        self._ensure_initialized()
        result = self._call("tools/call", {"name": name, "arguments": arguments})
        if "error" in result:
            raise RuntimeError(f"MCP error en {name}: {result['error']}")
        content_list = result.get("result", {}).get("content", [])
        for item in content_list:
            if item.get("type") == "text":
                return item.get("text", "")
        return ""

    def search_funds(self, query: str) -> List[FundSummary]:
        text = self._call_tool("search_funds", {"query": query})
        isins = re.findall(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", text)
        names = re.findall(r"\b([A-Z][A-Za-z0-9 .&'-]+?)\s*\(", text)
        funds = []
        for i, isin in enumerate(isins):
            name = names[i] if i < len(names) else f"Fund {isin}"
            funds.append(FundSummary(isin=isin, name=name.strip()))
        return funds

    def get_fund_details(self, isin: str) -> FundDetails:
        text = self._call_tool("get_funds", {"isins": [isin]})
        name_match = re.search(r"([A-Z][A-Za-z0-9 .&'()-]+?)\s*\(", text)
        ter_match = re.search(r"TER\s*([\d,]+)%", text)
        srri_match = re.search(r"SRRI\s*(\d+)", text)
        rating_match = re.search(r"Rating\s*(\d+)\s*★", text)
        volat_match = re.search(r"Volat\.\s*3A\s*([\d,]+)%", text)
        aum_match = re.search(r"AUM\s*([\d ]+)\s*M", text)
        rv_match = re.search(r"RV\s*([\d,]+)%", text)
        rf_match = re.search(r"RF\s*([\d,]+)%", text)

        name = name_match.group(1).strip() if name_match else f"Fondo {isin}"
        equity = float(rv_match.group(1).replace(",", ".")) if rv_match else 0.0
        fixed = float(rf_match.group(1).replace(",", ".")) if rf_match else 0.0
        other = max(0.0, 100.0 - equity - fixed)

        return FundDetails(
            isin=isin,
            name=name,
            ter=float(ter_match.group(1).replace(",", ".")) if ter_match else 0.0,
            risk_level=int(srri_match.group(1)) if srri_match else 0,
            asset_allocation=AssetAllocation(
                equity_pct=equity,
                fixed_income_pct=fixed,
                other_pct=other,
            ),
        )

    def compare_funds(self, isins: List[str]) -> ComparisonResult:
        text = self._call_tool("compare_funds", {"funds": isins})
        comparisons = []
        for isin in isins:
            comparisons.append(FundComparison(
                isin=isin, name=f"Fund {isin}", ter=0.0, risk_level=0, category="",
            ))
        return ComparisonResult(funds=comparisons)
