# CDR Kubernetes Lab

## Environment

- Kind: v0.32.0
- Kubernetes: v1.36.1
- Cluster: cdr-lab
- Namespace: cdr-lab
- Application: CDR FastAPI
- Image: cdr-api-monitoring:0.1.0
- Service: ClusterIP, port 8080

## Verified Results - 2026-12-11

| Test | Result |
|---|---|
| Cluster creation | PASS |
| Image loading | PASS |
| Deployment | PASS |
| Service connectivity | PASS |
| Scaling from 1 to 2 | PASS |
| Pod replacement | PASS |
| Service after recovery | PASS |
| Scale down to 1 | PASS |
| Manifest validation | PASS |

## Reproduction

From the repository root on the lab server:

    AUDIT="$HOME/cdr-audit-member04"
    export KUBECONFIG="$AUDIT/kubernetes/kubeconfig"
    export PATH="$AUDIT/bin:$PATH"

Create the cluster if not already present:

    sudo "$AUDIT/bin/kind" create cluster \
      --name cdr-lab \
      --image kindest/node:v1.36.1@sha256:3489c7674813ba5d8b1a9977baea8a6e553784dab7b84759d1014dbd78f7ebd5 \
      --config kubernetes/kind-config.yaml \
      --kubeconfig "$KUBECONFIG" \
      --wait 180s

    sudo chown "$(id -u):$(id -g)" "$KUBECONFIG"
    chmod 600 "$KUBECONFIG"

Build and load the application image:

    sudo docker build -f api/Dockerfile \
      -t cdr-api-monitoring:0.1.0 .

    sudo "$AUDIT/bin/kind" load docker-image \
      cdr-api-monitoring:0.1.0 --name cdr-lab

Deploy and test:

    kubectl apply -f kubernetes/cdr-api.yaml
    kubectl -n cdr-lab rollout status deployment/cdr-api
    bash kubernetes/tests/test_scaling_recovery.sh

## Evidence

Execution logs are stored in evidence/.

## Security and Resource Limits

- Non-root application container.
- No privileged application container.
- No external application port.
- CPU limit: 500m per application Pod.
- Memory limit: 256Mi per application Pod.
- Kubernetes API bound to localhost.

## Limitations

- Single-node educational cluster.
- Application uses synthetic mock data.
- ClickHouse integration is pending.
- Scaling is manual, not HPA.
- Pod recovery does not establish node-level HA.
- Continuous availability during recovery was not measured.
- Kubeconfig must never be committed.
