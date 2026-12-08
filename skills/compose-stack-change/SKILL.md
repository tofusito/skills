---
name: compose-stack-change
description: Change a Docker Compose stack safely - backup, inspect, edit by pattern, validate, redeploy one service, then verify health, logs and the real response. Use when the user asks to change, update, fix or add a service, image, port, volume, label or environment variable in a compose file on a server, including stacks managed by a UI such as Dockhand or Portainer.
---

# Compose stack change

Small, reversible steps. Every change ends with proof that the service answers.

## Steps

1. **Find the real file and project name.** Stacks managed by a UI keep their compose file in the tool's data
   folder, not where you expect. Read both from a running container of the stack:
   ```bash
   docker inspect -f '{{index .Config.Labels "com.docker.compose.project"}} {{index .Config.Labels "com.docker.compose.project.config_files"}}' CONTAINER
   ```
   If the tool runs in its own container, that path is inside the tool's container; find the matching host folder
   from the tool's volume mounts.
2. **Back up** next to it with a timestamp: `cp compose.yaml compose.yaml.bak-$(date +%Y%m%d-%H%M%S)`.
3. **Read before editing**: the service block, its `.env` file and which variables it uses. A missing variable
   becomes an empty string silently.
4. **Edit by pattern**, the smallest change that works. Keep indentation, comments and key order. Never rewrite
   the whole file from memory.
5. **Validate**: `docker compose -p PROJECT -f compose.yaml config -q`. Fix before going on.
6. **Redeploy only that service**: `docker compose -p PROJECT -f compose.yaml up -d --no-deps SERVICE`. Always pass
   `-p` with the project name from step 1; without it compose can guess another name and start a second copy of
   the stack.
7. **Verify against the real artifact**:
   - `docker inspect` shows the new value (image, env name, label, port);
   - health is `healthy` or the status is `Up` for more than 30 seconds;
   - `docker compose -p PROJECT -f compose.yaml logs --tail 50 SERVICE` has no new errors;
   - `curl -fsS` the URL and check the content, not only the status code.
8. **Report** the diff, the checks and where the backup is. If a check fails, restore the backup and redeploy.

## Pitfalls

- `privileged`, `cap_add`, the Docker socket or `network_mode: host` widen access. Do not add them unless asked,
  and say so in the report.
- A UI-managed stack can overwrite manual edits on its next deploy. Make the change in the UI or its file.
- `restart` does not reread the compose file; `up -d` does.
- In the compose file, a literal `$` must be written `$$`; `.env` values follow their own quoting rules.
- Image tag `latest` makes rollback guesswork; pin a version when you touch the image.

## Never

Print secrets from `.env`, touch other stacks, volumes, networks or the firewall, or run `down -v`.
