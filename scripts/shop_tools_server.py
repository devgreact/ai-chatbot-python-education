# 계산 도구를 가진 MCP 서버 (내 컴퓨터 안에서만 실행됨)
# 이 파일을 직접 실행하지 않아도 됩니다. 다른 프로그램이 이 파일을 자식 프로세스로 실행해서 연결합니다.

from fastmcp import FastMCP

mcp = FastMCP("shop-tools")

@mcp.tool
def multiply(a: int, b: int) -> int:
    """두 수를 곱합니다."""
    return a * b

@mcp.tool
def add(a: int, b: int) -> int:
    """두 수를 더합니다."""
    return a + b

@mcp.tool
def divide(a: int, b: int) -> float:
    """나눕니다."""
    return a / b

@mcp.tool
def count_chars(text: str) -> int:
    """글자 수를 셉니다."""
    return len(text)

if __name__ == "__main__":
    mcp.run(show_banner=False)