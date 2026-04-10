"""CLI entry point for mcp-mdns."""


from mcp_mdns import close_zeroconf, mcp


def main() -> int:
    """Run the MCP server."""
    try:
        mcp.run()
        return 0
    except KeyboardInterrupt:
        return 0
    finally:
        close_zeroconf()


if __name__ == "__main__":
    raise SystemExit(main())
