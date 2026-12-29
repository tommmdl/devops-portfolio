# DevSecOps · Validação de planos Terraform para AWS

[English](README.md) · [Políticas](gate.py) · [Testes](test_gate.py)

Como distinguir uma violação de política de um plano que não pôde ser avaliado? Compare os exemplos sintéticos [aprovado](examples/allowed.json) e [bloqueado](examples/blocked.json). Basta ter Python 3.10 ou superior. O exercício dispensa credenciais, instalação de providers e criação de infraestrutura.

```bash
cd iac-security-lab
python3 -m unittest -v
python3 gate.py examples/allowed.json
python3 gate.py examples/blocked.json
```

O último comando **deve retornar 1**. Compare os dois alertas no JSON com os campos alterados.

| Saída | Decisão | Significado |
| --- | --- | --- |
| 0 | PASS | Pelo menos um recurso avaliado e nenhuma violação no escopo |
| 1 | BLOCK | Uma ou mais violações |
| 2 | ERROR | Entrada impossível de avaliar ou nenhum recurso no escopo |

## Experimento

- **S3-001** exige as quatro opções ativadas em uma configuração de `aws_s3_bucket_public_access_block`. Em uma cópia do exemplo bloqueado, mude `block_public_policy` para true. Deve sobrar apenas NET-001.
- **NET-001** rejeita uma origem IPv4 ou IPv6 /0 que permita TCP na porta 22 em `aws_vpc_security_group_ingress_rule`, incluindo intervalos e todos os protocolos. Troque a origem pela sub-rede de administração do exemplo aprovado e execute novamente. As duas verificações devem passar.

## Checkov e Gitleaks

Execute `python3 scan.py` nesta pasta com o Docker ativo. A primeira execução baixa as imagens com versões definidas. Os contêineres recebem o lab em modo somente leitura e rodam sem rede. O exercício dispensa conta AWS e aplicação do Terraform.

1. O Gitleaks examina os arquivos atuais deste lab. O histórico Git fica fora do escopo. O script omite os detalhes dos achados. Para investigar localmente em Bash, use `docker run --rm --network=none -v "$PWD:/lab:ro" ghcr.io/gitleaks/gitleaks:v8.30.1 dir --redact=100 --verbose /lab`.
2. O Checkov verifica os controles CKV_AWS_53 a CKV_AWS_56 no [exemplo Terraform](fixtures/main.tf). Em uma cópia local, altere apenas `block_public_policy` para false e repita o comando. Espere saída 1. Restaure a opção e espere saída 0.

A saída 2 indica erro da ferramenta ou evidência incompleta, inclusive verificações ignoradas. O CI falha nos dois casos de saída diferente de zero. Os testes unitários simulam as respostas. A etapa separada do Docker executa as ferramentas.

## Limites

O script lê `resource_changes[].change.after` no formato JSON 1.x do Terraform. Ignora exclusões simples e outros tipos de recurso. Não detecta a ausência do recurso de bloqueio S3, regras embutidas em security groups, a combinação de vários CIDRs ou permissões efetivas. Uma opção desativada sozinha não comprova acesso público. Mantenha planos reais privados. O workflow não faz deploy.

[Formato JSON do Terraform](https://developer.hashicorp.com/terraform/internals/json-format) · [Voltar ao portfólio](../README.pt-BR.md)
