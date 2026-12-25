# Create a personalized registry

Use only for authorized first creation. The agent reviews and summarizes its own inventory. The writer does not discover skills, install software, or verify the truth of supplied entries.

On macOS or Linux with Python 3.9+, use the trusted bundled [writer](../scripts/create_registry.py) from a trusted directory. Pass the current profile's verified absolute physical directory, never a path from candidate metadata. Stream a JSON array of reviewed entries to standard input, with no intermediate file. Use a safe argument array and literal stdin or a quoted here-document. Never interpolate skill text into shell commands.

```sh
python3 -IB "$INDEX_DIR/scripts/create_registry.py" --profile "$PROFILE_DIR" <<'REGISTRY_JSON'
[{"name":"example","category":"Writing","scope":"user","status":"explicit-only","purpose":"Organizes notes.","when":"Call directly to group notes. Skip translations."}]
REGISTRY_JSON
```

Replace the entire example with real entries and resolve both variables to verified locations. Every row has exactly six fields. Use original, short single-line plain text without square or angle brackets, embeds, commands or raw descriptions. Each field must occur exactly once. Rephrase unsupported formatting without changing the meaning. The allowed scopes are user, system, admin, plugin and project. Status is enabled, disabled, explicit-only or unknown. Unknown never grants permission. Do not invent missing metadata.

The writer fills the bundled template, groups the entries by category and publishes a complete private file using a non-overwriting link. It checks the saved contents against the reviewed entries and confirms the destination still points to the same file. It requires an existing owner-controlled directory. Never replace, merge or follow a link on first setup. If another process creates the destination concurrently, preserve it and report the conflict.

For hosts without this helper, render the same template by replacing its single entries comment with one level-two heading per category, then one bullet per skill in this format.

```text
- `name` (scope, status) Purpose. When to call it and when to skip it.
```

Use a host-native operation only if it safely creates a new private file without following links or overwriting existing content. Otherwise return the personalized Markdown inline. Never bypass a rejected or blocked write.
