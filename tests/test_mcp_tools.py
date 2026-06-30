from app.mcp.company_tools import get_company_info


def test_company_tool():

    result = get_company_info()

    assert result["name"] == "VELLOE"