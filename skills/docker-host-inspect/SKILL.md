---
name: docker-host-inspect
description: Read-only inspection of a Docker host - running containers, health, restarts, resource use, disk, volumes, exposed ports and risky settings - with a short report of what needs attention. Use when the user asks how their server or containers are doing, why a service is down or slow, what is using disk, or before changing a stack.
---

# Docker host inspect

Look, do not touch. This skill only reads; changes go through `compose-stack-change`.

## Steps

1. **Overview.**
   ```bash
   docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
   docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'
   ```
2. **What needs attention.** Containers that are `Exited` (non-zero), `Restarting`, `unhealthy`, or with a high
   restart count:
   ```bash
   docker ps -aq | xargs -r docker inspect -f '{{.Name}} restarts={{.RestartCount}} health={{if .State.Health}}{{.State.Health.Status}}{{end}}'
   ```
3. **Logs of each problem container**, last lines only: `docker logs --tail 50 NAME`. Quote the error line; do
   not guess the cause from the status alone.
4. **Disk.** `df -h /`, `docker system df`, and the largest volumes
   (`docker system df -v`). Report reclaimable space, but do not prune.
5. **Risky settings**, per container: `privileged: true`, added capabilities, host network, the Docker socket
   mounted, ports bound to `0.0.0.0` that should be internal, images on `latest`:
   ```bash
   docker ps -q | xargs -r docker inspect -f '{{.Name}} priv={{.HostConfig.Privileged}} caps={{.HostConfig.CapAdd}} net={{.HostConfig.NetworkMode}} ports={{json .HostConfig.PortBindings}}'
   docker ps -q | xargs -r docker inspect -f '{{.Name}}{{range .Mounts}} {{.Source}}{{end}}' | grep docker.sock
   ```
   An empty `HostIp` in `ports` means the port listens on every interface.
6. **Report**: one line per finding, worst first: what, evidence (the command output), suggested fix. End with
   "all good" items in one line so the user knows they were checked.

## Never

- `docker rm`, `prune`, `restart`, `stop`, `compose up/down` or any edit. Propose them instead.
- Print environment variables (`docker inspect` shows them): they often hold secrets. Use `-f` templates that
  leave `.Config.Env` out.
- Touch other people's volumes, networks, firewall rules or users.

## Does not check

Host firewall, OS updates, backups, or what happens inside the application.
