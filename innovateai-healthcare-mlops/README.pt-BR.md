# MLOps · Previsão de eventos sintéticos

[English](README.md) · [Resultados locais](evidence.json) · [Testes](test_lab.py)

O modelo supera uma previsão constante em períodos posteriores? A API carrega o mesmo arquivo que passou na avaliação? Este laboratório simula um evento em 12 meses com três sinais fictícios. Não há interpretação clínica, entrada de dados de pacientes ou dependência da AWS.

## Execução local

Use Python 3.12 na raiz do repositório. Execute os comandos curl em outro terminal.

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

A regressão logística usa 1.000 indivíduos fictícios de 2022. A validação usa 1.000 de 2023 e o teste outros 1.000 de 2024. A média do primeiro sinal muda ao longo do tempo. O simulador conhece o resultado de cada indivíduo após 12 meses. A referência usa a frequência de eventos de 2022 para todos.

| Período | Brier da referência | Brier do modelo |
| --- | ---: | ---: |
| Validação 2023 | 0,180593 | 0,150599 |
| Teste 2024 | 0,197453 | 0,160125 |

Quanto menor o erro quadrático médio das probabilidades, melhor. O modelo precisa superar a referência nos dois períodos. Reutilizar o teste fixo serve para detectar regressões. Uma validação independente exigiria novos dados. O SHA-256 detecta trocas acidentais de arquivo. Ele não protege contra a substituição simultânea do relatório e do modelo.

## Infraestrutura local

Desligue a API local antes de começar. Use Docker, kind, kubectl e Terraform. Crie um cluster descartável novo. Confira no plano se apenas um Deployment será criado. O provider aponta para o contexto local indicado.

```bash
docker build -t synthetic-risk:lab .
kind create cluster --name health-lab
kind load docker-image synthetic-risk:lab --name health-lab
terraform init
terraform plan
terraform apply
kubectl --context kind-health-lab port-forward deployment/synthetic-risk 8080:8080
```

Com o encaminhamento ativo, execute uma instância dedicada do Prometheus no host com `prometheus --config.file=prometheus.yml`. Importe [grafana.json](grafana.json) e escolha essa fonte. Faça chamadas a /demo entre coletas. O painel mede volume de requisições. Para medir a qualidade do modelo seria preciso comparar previsões e resultados após 12 meses. Encerre o encaminhamento antes de limpar o ambiente.

```bash
terraform destroy
kind delete cluster --name health-lab
```

## Limites e custos

A API é uma demonstração de processo único. Mantenha o contêiner isolado. O workflow testa o código e constrói a imagem sem publicá-la. Os resultados locais cobrem somente Python. Nenhum recurso de nuvem é criado. Para estimar custo por mil previsões, divida o custo de computação e monitoramento pelo número de previsões bem-sucedidas e multiplique por mil. Em períodos sem tráfego, registre o custo ocioso separadamente.
