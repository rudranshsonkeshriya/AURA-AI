
from pathlib import Path

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("AURA Filesystem Server")

WORKSPACE = (
    Path(__file__).resolve().parent.parent
    / "workspace"
).resolve()

WORKSPACE.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 100_000

ALLOWED_EXTENSIONS = {
    ".txt",
    ".md",
    ".json",
    ".csv",
    ".log"
}


def safe_path(filename: str):

    requested = Path(filename)

    if requested.is_absolute() or requested.drive:
        raise ValueError(
            "Absolute paths are not allowed."
        )

    target = (WORKSPACE / requested).resolve()

    if not target.is_relative_to(WORKSPACE):
        raise ValueError(
            "Access outside workspace is denied."
        )

    return target


@mcp.tool()
def list_files() -> dict:
    """List files available in AURA's workspace."""

    try:

        files = []

        for item in WORKSPACE.iterdir():

            if item.is_symlink():
                continue

            if item.is_file():

                files.append({
                    "name": item.name,
                    "size_bytes": item.stat().st_size,
                    "extension": item.suffix
                })

        return {
            "success": True,
            "total_files": len(files),
            "files": files
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


@mcp.tool()
def read_file(filename: str) -> dict:
    """Read a supported text file inside the workspace."""

    try:

        path = safe_path(filename)

        if not path.is_file():
            raise ValueError("File not found.")

        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            raise ValueError(
                "Unsupported file type."
            )

        with path.open("rb") as file:
            data = file.read(MAX_FILE_SIZE + 1)

        if len(data) > MAX_FILE_SIZE:
            raise ValueError(
                "File exceeds maximum allowed size."
            )

        content = data.decode("utf-8")

        return {
            "success": True,
            "filename": filename,
            "content": content
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


@mcp.tool()
def create_file(filename: str, content: str) -> dict:
    """Create a new text file without overwriting existing files."""

    try:

        path = safe_path(filename)

        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            raise ValueError(
                "Unsupported file type."
            )

        data = content.encode("utf-8")

        if len(data) > MAX_FILE_SIZE:
            raise ValueError(
                "Content exceeds maximum allowed size."
            )

        with path.open("xb") as file:
            file.write(data)

        return {
            "success": True,
            "filename": filename,
            "size_bytes": len(data),
            "message": "File created successfully."
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


@mcp.tool()
def get_workspace_info() -> dict:
    """Retrieve information about the restricted workspace."""

    return {
        "success": True,
        "workspace": WORKSPACE.name,
        "allowed_extensions": sorted(
            ALLOWED_EXTENSIONS
        ),
        "maximum_file_size_bytes": MAX_FILE_SIZE,
        "permissions": {
            "read": True,
            "create": True,
            "overwrite": False,
            "delete": False,
            "external_access": False
        }
    }


if __name__ == "__main__":
    try:
        mcp.run(transport="stdio")
    except KeyboardInterrupt:
        pass
