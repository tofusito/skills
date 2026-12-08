---
name: compose-k8s-security-review
description: Review Docker Compose files and Kubernetes manifests for security and reliability problems (hardcoded secrets, privileged containers, Docker socket mounts, host namespaces, exposed database ports, mutable image tags, missing limits, probes and non-root users) and propose concrete fixes. Use when the user shares a docker-compose.yml, a Kubernetes YAML or Helm output, or asks if a deployment is safe.
---

# Compose and Kubernetes security review

A fixed rule set, so two reviews of the same file give the same answer. Same rules as the YamlGuard demo:
https://tofusito.github.io/yamlguard/

## Steps

1. Read every file. For Helm, review the rendered output (`helm template`), not the templates.
2. Go service by service (Compose) or container by container (Kubernetes, including `initContainers`) through the
   rules below. Only report what the file shows. Do not assume defaults from other files you have not seen.
3. Report:
   - A score: start at 100 and subtract 25 per critical, 15 per high, 7 per medium and 3 per low finding (minimum 0).
   - Findings sorted by severity: rule ID, where (service or kind/name/container), why it matters in one line.
   - A fixed YAML snippet for each critical and high finding.
4. Never print secret values you found. Name the variable and say "move it to a secret".

## Docker Compose rules

| ID | Severity | Finding |
| --- | --- | --- |
| DC001 | critical | Secret-looking value hardcoded in `environment` (keys like PASSWORD, SECRET, TOKEN, API_KEY, PRIVATE_KEY, JWT, ACCESS_KEY, CLIENT_SECRET) |
| DC002 | critical | `privileged: true` |
| DC003 | critical / high | Docker socket mounted (high if `:ro`, still lets the container read everything) |
| DC004 | high | `network_mode: host` or `pid: host` |
| DC005 | high | Sensitive port published on all interfaces (3306, 5432, 6379, 27017, 9200, 9300, 2375, 2376, 5984, 11211, 1433, 1521, 9090, 9000, 2379). Fix: bind to `127.0.0.1:` or drop the `ports` entry |
| DC006 | medium | Image without tag, or a floating tag (`latest`, `edge`, `dev`, `main`, `master`). A `@sha256:` digest is fine |
| DC007 | medium | No `restart` policy |
| DC008 | medium | Missing `cap_drop: [ALL]` or `security_opt: ["no-new-privileges:true"]` (both needed) |
| DC009 | medium | No CPU or memory limits (`deploy.resources.limits`, `mem_limit` or `cpus`) |
| DC010 | low | Root filesystem writable (`read_only: true` missing) |
| DC011 | low | No `healthcheck` |
| DC012 | low | No explicit non-root `user` |

## Kubernetes rules

| ID | Severity | Finding |
| --- | --- | --- |
| K8S001 | critical | Secret-looking value hardcoded in `env[].value` (use `valueFrom.secretKeyRef`) |
| K8S002 | critical | `securityContext.privileged: true` |
| K8S003 | critical | `hostNetwork`, `hostPID` or `hostIPC` set to true on the pod |
| K8S004 | high | `allowPrivilegeEscalation` not set to false |
| K8S005 | high | Runs as UID 0, or `runAsNonRoot` not enforced |
| K8S006 | medium | Capabilities not dropped (`capabilities.drop: [ALL]`) |
| K8S007 | medium | `readOnlyRootFilesystem` not true |
| K8S008 | medium | Image without tag or a floating tag (same list as DC006) |
| K8S009 | medium | Missing CPU or memory requests or limits |
| K8S010 | low | Missing `livenessProbe` or `readinessProbe` |

## Judgement calls

- Some findings are on purpose (a monitoring agent needs `hostPID`, a CI runner needs the Docker socket). Report them
  anyway, and say what would make them acceptable (dedicated node, read-only, rootless runtime).
- Severity is about the file alone. If the user says the host is not reachable from the internet, keep the severity
  and add the context to the note.
