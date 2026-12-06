# Wisecow on Kubernetes + DevOps scripts

## Problem 1 – Wisecow

| Item | File |
|---|---|
| App source | `wisecow.sh` |
| Image | `Dockerfile` (Debian slim, non-root) |
| Manifests | `k8s/` – Deployment, Service, cert-manager Issuer, TLS Ingress |
| CI/CD | `.github/workflows/ci-cd.yaml` |

### Run locally
```bash
docker build -t wisecow .
docker run -p 4499:4499 wisecow
curl localhost:4499
```

### Deploy to Kubernetes (e.g. minikube/kind)
Prereqs: an NGINX ingress controller and [cert-manager](https://cert-manager.io).
```bash
kubectl apply -f k8s/
echo "$(minikube ip) wisecow.local" | sudo tee -a /etc/hosts
curl -k https://wisecow.local
```
TLS is terminated at the Ingress with a cert-manager issued certificate (secret `wisecow-tls`); HTTP redirects to HTTPS.

### CI/CD
* Every push to `main` builds the image and pushes it to `ghcr.io/<owner>/wisecow` (`latest` and short-SHA tags). PRs build only.
* The `deploy` job runs after a successful build, pins the new SHA tag in the Deployment and runs `kubectl apply` + rollout status.
  Add a repo secret **`KUBE_CONFIG`** (base64 of a kubeconfig reachable from GitHub runners); without it the deploy job is skipped.
* If the GHCR package is private, make it public or add an imagePullSecret.

## Problem 2 – Scripts (Python)
Objectives chosen: **1. System Health Monitoring** and **4. Application Health Checker**.
```bash
pip install -r problem2/requirements.txt
python3 problem2/system_health.py --cpu 80 --mem 80 --disk 80 --log health.log
python3 problem2/app_health_checker.py https://example.com http://localhost:9999 --timeout 5
```
