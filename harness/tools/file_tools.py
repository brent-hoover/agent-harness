import asyncio
import glob
import os

from ..models.tool import Tool, ToolFunction, ToolParameter, ToolParameters

COMMAND_TIMEOUT = 60  # seconds




def read_file(tool_input):
    try:
        with open(tool_input["path"]) as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File not found: {tool_input['path']}"
    except PermissionError:
        return f"Error: Permission denied: {tool_input['path']}"
    except IsADirectoryError:
        return f"Error: Path is a directory, not a file: {tool_input['path']}"
    except UnicodeDecodeError:
        return f"Error: File is not valid text (binary file?): {tool_input['path']}"

read_file_tool = Tool(
    function=ToolFunction(
        name="read_file",
        description="Read a file from disk.",
        parameters=ToolParameters(
            properties={
                "path": ToolParameter(
                    type="string",
                    description="File path to read"
                )
            },
            required=["path"]
        )
    ),
    handler=read_file
)





def write_file(tool_input):
    path = tool_input["path"]
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            f.write(tool_input["content"])
        return f"Wrote {len(tool_input['content'])} chars to {path}"
    except PermissionError:
        return f"Error: Permission denied: {path}"
    except IsADirectoryError:
        return f"Error: Path is a directory, not a file: {path}"
    except OSError as e:
        return f"Error: Cannot write to {path}: {e.strerror}"

write_file_tool = Tool(
    function=ToolFunction(
        name="write_file",
        description="Write a file to disk.",
        parameters=ToolParameters(
            properties={
                "path": ToolParameter(
                    type="string",
                    description="File path to write"
                ),
                "contents": ToolParameter(
                    type="string",
                    description="Contents to write to the file"
                )
            },
            required=["path"]
        )
    ),
    handler=write_file
)

def list_directory(tool_input):
    path = tool_input.get("path", ".")
    try:
        entries = []
        for entry in sorted(os.listdir(path)):
            full = os.path.join(path, entry)
            kind = "dir" if os.path.isdir(full) else "file"
            entries.append(f"[{kind}] {entry}")
        return "\n".join(entries) if entries else "Empty directory."
    except FileNotFoundError:
        return f"Error: Directory not found: {path}"
    except PermissionError:
        return f"Error: Permission denied: {path}"
    except NotADirectoryError:
        return f"Error: Not a directory: {path}"

list_directory_tool = Tool(
    function=ToolFunction(
        name="list_directory",
        description="List the contents of a directory",
        parameters=ToolParameters(
            properties={
                "path": ToolParameter(
                    type="string",
                    description="File path to write"
                ),
            },
            required=["path"]
        )
    ),
    handler=list_directory
)

def search_files(tool_input):
    pattern = tool_input["pattern"]
    path = tool_input.get("path", ".")
    try:
        matches = glob.glob(os.path.join(path, pattern), recursive=True)
    except OSError as e:
        return f"Error: Cannot search {path}: {e.strerror}"
    if not matches:
        return "No files found."
    return "\n".join(sorted(matches))


def search_content(tool_input):
    pattern = tool_input["pattern"]
    path = tool_input.get("path", ".")
    file_glob = tool_input.get("file_pattern", "**/*")

    results = []
    for filepath in glob.glob(os.path.join(path, file_glob), recursive=True):
        if not os.path.isfile(filepath):
            continue
        try:
            with open(filepath, errors="ignore") as f:
                for i, line in enumerate(f, 1):
                    if pattern in line:
                        results.append(f"{filepath}:{i}: {line.rstrip()}")
        except (PermissionError, IsADirectoryError):
            continue

    if not results:
        return "No matches found."
    return "\n".join(results[:50])  # cap output


async def run_command(tool_input):
    cmd = [tool_input["command"], *tool_input.get("flags", []), *tool_input.get("arguments", [])]
    timeout = tool_input.get("timeout", COMMAND_TIMEOUT)
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            stdin=asyncio.subprocess.DEVNULL,
        )
    except FileNotFoundError:
        return f"Error: Command not found: {tool_input['command']}"
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except TimeoutError:
        proc.kill()
        return f"Command timed out after {timeout}s"
    output = stdout.decode(errors="replace")
    if stderr:
        output += "\n" + stderr.decode(errors="replace")
    if proc.returncode != 0:
        output = f"Exit code {proc.returncode}\n{output}"
    return output




