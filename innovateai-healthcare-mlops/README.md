# Synthetic risk scoring · MLOps lab

[Português](README.pt-BR.md) · [Local results](evidence.json) · [Tests](test_lab.py)

Can a new model beat a constant prediction on later cohorts and still load the exact artifact we tested? This offline demo uses fictional signals and a simulated binary event within one year. It has no clinical interpretation. No patient input, external dataset or AWS account is needed.

## Run locally

Use Python 3.12 from the repository root. Run the curl commands in a second terminal.

```bash
cd innovateai-healthcare-mlops
python3 model.py
python3 -m unittest -v
python3 server.py
```

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/demo
curl http://127.0.0.1:8080/metrics
```

Training fits logistic regression to 1,000 simulated subjects from 2022. Two independent cohorts of 1,000 each represent 2023 and 2024. The generator shifts the first signal over time. All outcomes are simulated with complete follow-up. The baseline predicts the training event rate for everyone.

| Cohort | Constant Brier score | Model Brier score |
| --- | ---: | ---: |
| Validation 2023 | 0.180593 | 0.150599 |
| Test 2024 | 0.197453 | 0.160125 |

Lower is better. The build requires lower mean squared probability error in both cohorts. Repeated use of this fixed test set makes it a regression fixture. Reserve fresh external data for independent validation. The SHA-256 check catches mismatched files, but anyone able to replace both files can change the result.

## Local infrastructure

Stop the local API first. Use a new disposable kind cluster with Docker, kubectl and Terraform. Review the plan for one Deployment. The provider targets only the named local context.

```bash
docker build -t synthetic-risk:lab .
kind create cluster --name health-lab
kind load docker-image synthetic-risk:lab --name health-lab
terraform init
terraform plan
terraform apply
kubectl --context kind-health-lab port-forward deployment/synthetic-risk 8080:8080
```

With the port forward active, run a dedicated host Prometheus process using `prometheus --config.file=prometheus.yml`. Import [grafana.json](grafana.json) into Grafana and choose this Prometheus source. Call /demo repeatedly across scrapes. The panels show request volume, not model quality. Stop the forward before cleanup.

```bash
terraform destroy
kind delete cluster --name health-lab
```

## Scope and cost

The single-process demo binds to loopback locally. Keep the container isolated. CI runs tests and builds the image without pushing it. The local evidence covers Python only. No cloud resources are provisioned. For capacity planning, divide total compute and monitoring cost by successful scores and multiply by 1,000. Report idle costs separately when there is no traffic.
