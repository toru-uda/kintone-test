# Agent instructions

## kintone operations

- Use the configured kintone MCP server for kintone operations by default.
- For attachment uploads, additions, and downloads, follow the procedure in `SKILL.md` and use `python3 ./kintone_files.py` from the working directory.
- Do not call the kintone REST API directly with custom code, HTTP clients, or command-line tools. The documented attachment script is the sole exception; do not replace it with direct API calls.
- Follow `SKILL.md` for attachment-operation approvals, required inputs, and verification. Do not expose credentials or ask users to paste secret values into chat.
