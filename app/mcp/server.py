from mcp.server.fastmcp import FastMCP

mcp = FastMCP("velloe-mcp-server")


@mcp.tool()
def health_check():
    return {"status": "ok", "service": "velloe-mcp"}