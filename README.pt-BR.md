# Platform Engineering Labs

[English](README.md) · Português

Este é o ponto de entrada dos meus labs de engenharia de plataforma. O fio condutor é uma aplicação de notas com API e PostgreSQL: primeiro ela roda em containers; depois entram publicação de imagens, Kubernetes, GitOps, observabilidade e recuperação.

Cada repositório guarda o código, como executar o exercício e o que aconteceu nos testes. Também entram os builds quebrados, os restores com avisos e as investigações que ainda têm perguntas abertas.

**[Arquitetura geral](docs/architecture.md) · [Ordem de estudo](docs/study-guide.md) · [Resultados e evidências](docs/results.md)**

## Uma visão do conjunto

```mermaid
flowchart TB
  App["Aplicação de notas: API e PostgreSQL"]
  App --> Docker["Docker Compose"]
  App --> Kube["Kubernetes e GitOps"]
  Kube --> Obs["Métricas, logs, traces e alertas"]
  App --> Recovery["Ambientes próprios de backup, DR e failover"]
  App --> Chaos["Ambiente isolado de Chaos Mesh"]
```

Os labs reaproveitam a aplicação em ambientes diferentes. O [mapa de arquitetura](docs/architecture.md) detalha a publicação no GHCR, o papel do Argo CD e quais componentes são compartilhados. Jenkins, Terraform e Ansible têm exercícios próprios, conectados pela trilha de estudo. O Firecracker acrescenta uma trilha independente de microVMs em Linux/KVM; a aplicação de notas ainda não foi executada nesse guest.

## Alguns resultados para abrir primeiro

| Pergunta | Onde olhar |
| --- | --- |
| O que acontece quando uma réplica some? | [Captura na matriz de resiliência](https://github.com/tommmdl/chaos-lab/blob/main/docs/resilience-timeouts.md): 146 verificações no CI e cinco timeouts TCP reproduzidos; um backend continua sem identificação. |
| A aplicação consegue ir para outro cluster e voltar? | [Failover e failback](https://github.com/tommmdl/failover-lab/blob/main/docs/validation.md): 48 verificações locais e no CI, com bloqueio do escritor anterior e reconciliação de uma escrita incerta. |
| O backup realmente restaura? | [Recuperação entre clusters](https://github.com/tommmdl/disaster-recovery-lab/blob/main/docs/validation.md): 32 verificações locais e no CI, com dados conferidos e dois avisos do restore mantidos. |
| A imagem publicada é a que passou pelos testes? | [Entrega pelo GitHub Actions](https://github.com/tommmdl/github-actions-lab/blob/main/docs/validation.md): execução registrada com 23 testes e conferência da identidade da imagem até o pull do GHCR. |
| A microVM realmente inicia e encerra? | [Kernel e imagem do zero](https://github.com/tommmdl/firecracker-lab/blob/main/docs/build-from-source.md): dois boots locais aprovados após corrigir o shutdown, dez regressões e a falha inicial preservada; hardening continua pendente. |

Os números pertencem às execuções indicadas nos links. O [guia de resultados](docs/results.md) reúne outras evidências, incluindo self-heal, tracing e migrações de imagens com rollback testado.

## Exercício complementar de DevSecOps

[Validação de planos Terraform para AWS](iac-security-lab/README.pt-BR.md) · Compare dois planos sintéticos, corrija os alertas de S3 e SSH e veja como o pipeline trata valores desconhecidos. Roda offline com Python.

## Exercício complementar de MLOps

[Previsão de eventos sintéticos](innovateai-healthcare-mlops/README.pt-BR.md) · Treine um modelo, compare períodos e verifique o arquivo antes de iniciar a API local.

## Os 22 labs

| Etapa | Repositório | O que praticar |
| --- | --- | --- |
| 1 · Base | [linux-operations-lab](https://github.com/tommmdl/linux-operations-lab) | Ler memória, disco e carga antes de formular um diagnóstico. |
| 2 · Aplicação | [docker-lab](https://github.com/tommmdl/docker-lab) | Conectar API e banco, preservar dados e recuperar uma falha de dependência. |
| 3 · Entrega | [jenkins-lab](https://github.com/tommmdl/jenkins-lab) | Comparar builds de sucesso e falha e os artefatos dos dois. |
| 3 · Entrega | [github-actions-lab](https://github.com/tommmdl/github-actions-lab) | Testar uma revisão da aplicação e publicar a mesma imagem no GHCR. |
| 4 · Automação | [terraform-lab](https://github.com/tommmdl/terraform-lab) | Criar recursos Docker com módulos, observar drift e executar destroy. |
| 4 · Automação | [ansible-lab](https://github.com/tommmdl/ansible-lab) | Configurar dois alvos Docker, conferir idempotência e corrigir drift. |
| 5 · Cluster | [kubernetes-lab](https://github.com/tommmdl/kubernetes-lab) | Explorar réplicas, Services, PVCs, escala e rollback em kind. |
| 5 · Cluster | [kubernetes-config-lab](https://github.com/tommmdl/kubernetes-config-lab) | Praticar 26 exercícios de ConfigMaps, Secrets, TLS e Downward API. |
| 6 · Estado desejado | [argocd-lab](https://github.com/tommmdl/argocd-lab) | Comparar drift com self-heal desligado e ligado. |
| 6 · Imagens | [security-lab](https://github.com/tommmdl/security-lab) | Ler scans, entender bloqueios e testar alternativas sem ocultar achados. |
| 6 · Plataforma de entrega | [gitops-delivery-platform](https://github.com/tommmdl/gitops-delivery-platform) | Promover por PR GitOps uma imagem assinada e fixada por digest, com SBOM, integração em kind e referência Terraform de EKS validada sem apply. |
| 7 · Observabilidade | [monitoring-lab](https://github.com/tommmdl/monitoring-lab) | Consultar sondas HTTP no Prometheus e no Grafana. |
| 7 · Observabilidade | [logging-lab](https://github.com/tommmdl/logging-lab) | Seguir logs da API e do banco pelo Alloy, Loki e Grafana. |
| 7 · Observabilidade | [tracing-lab](https://github.com/tommmdl/tracing-lab) | Acompanhar spans HTTP/SQL e localizar logs pelo trace ID. |
| 7 · Observabilidade | [alerting-lab](https://github.com/tommmdl/alerting-lab) | Provocar falhas e conferir notificações, agrupamento e recuperação. |
| 7 · Observabilidade | [mimir-lab](https://github.com/tommmdl/mimir-lab) | Enviar métricas de dois Prometheus para tenants separados no Mimir e conferir persistência e recuperação. |
| 7 · Observabilidade | [mcp-metrics-lab](https://github.com/tommmdl/mcp-metrics-lab) | Consultar o Mimir e ler alertas do Prometheus via MCP. Verificar como o cliente trata uma consulta recusada ou um backend indisponível. |
| 8 · Recuperação | [backup-restore-lab](https://github.com/tommmdl/backup-restore-lab) | Restaurar recursos e dump PostgreSQL com Velero em outro namespace. |
| 8 · Recuperação | [disaster-recovery-lab](https://github.com/tommmdl/disaster-recovery-lab) | Recuperar em outro cluster com a origem do exercício parada e isolada. |
| 8 · Recuperação | [failover-lab](https://github.com/tommmdl/failover-lab) | Executar uma troca controlada com replicação síncrona e retorno dos dados. |
| 9 · Investigação | [chaos-lab](https://github.com/tommmdl/chaos-lab) | Exercitar falhas de Pods/rede e cruzar HTTP, alertas, pacotes e eventos do kernel. |
| 10 · MicroVMs | [firecracker-lab](https://github.com/tommmdl/firecracker-lab) | Construir kernel/rootfs com fontes fixados, testar boot e shutdown e examinar o hardening pendente. |

A [ordem de estudo](docs/study-guide.md) explica o que preparar, o que observar e quando avançar. Dá para começar por Linux e Docker ou abrir um resultado e voltar às peças que o sustentam.

## Como acompanhar e repetir

Cada README de lab tem seus pré-requisitos, instalação e limpeza. Várias integrações usam repositórios como pastas irmãs; o guia indica essas dependências. O portfólio não exige subir todos os ambientes ao mesmo tempo.

Os testes são de laboratório, em Docker/WSL, kind e microVMs Firecracker com KVM. Clusters no mesmo host compartilham um domínio de falha; os ensaios de recuperação não medem perda da máquina ou disponibilidade de produção. Scans e tempos de teste são fotografias das execuções registradas.

Usei um assistente de código (Claude Code) para escrever boa parte dos scripts, manifests e da documentação. As decisões são minhas: quais cenários testar e com quais ferramentas, o que conta como aprovado, a execução e a conferência de cada validação e a investigação das falhas, como o falso positivo na checagem de troca de Pods do chaos-lab e a suposição errada sobre a sequência de IDs no failover-lab. Cada afirmação aponta para um relatório que dá para repetir. O [diário](journal/README.md) registra a evolução; o [modelo de anotação](templates/daily-log.md) ajuda a guardar hipóteses, erros e próximos passos. O ritmo é livre, sem publicação diária automática.

Documentação em português e inglês · [Sobre a revisão do histórico](docs/history.md)
