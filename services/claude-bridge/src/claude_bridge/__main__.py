import os

import uvicorn


def main() -> None:
    uvicorn.run(
        "claude_bridge.app:create_app",
        factory=True,
        host=os.environ.get("BRIDGE_HOST", "0.0.0.0"),
        port=int(os.environ.get("BRIDGE_PORT", "8787")),
    )


if __name__ == "__main__":
    main()
