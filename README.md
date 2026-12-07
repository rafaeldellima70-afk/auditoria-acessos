# Auditoria Automatizada de Acessos (IAM)

Script em Python que faz uma **revisão de acessos**: cruza a base do RH com os acessos existentes nos sistemas e aponta riscos de segurança, como desligados com acesso, contas órfãs, acessos excessivos e conflitos de segregação de funções.

> **Dados 100% fictícios.** Projeto de estudo em Gestão de Identidades e Acessos.

## O problema

Toda empresa precisa garantir que cada pessoa tenha **apenas os acessos necessários para sua função** (princípio do menor privilégio). Na prática, os acessos se acumulam: alguém muda de área e mantém os perfis antigos, um desligamento não é comunicado a todos os sistemas, uma conta temporária nunca é removida.

A revisão periódica de acessos costuma ser feita em planilhas, de forma manual e demorada.

## O que o script verifica

| Severidade | Verificação | Por que é um risco |
|---|---|---|
| ALTA | Desligado com acesso ativo | Ex-funcionário ainda consegue entrar nos sistemas |
| ALTA | Conta órfã (sem dono no RH) | Ninguém responde pela conta; alvo clássico de ataque |
| ALTA | Conflito de segregação de funções (SoD) | Uma mesma pessoa consegue fraudar um processo do começo ao fim (ex.: cadastrar um fornecedor e aprovar o pagamento a ele) |
| MÉDIA | Acesso excessivo | Perfil que não está previsto para o cargo na matriz de acessos (RBAC) |

## Entradas

- `funcionarios.csv`: base do RH (matrícula, cargo, situação)
- `acessos.csv`: perfis de cada usuário em cada sistema
- `matriz_rbac.csv`: perfis previstos para cada cargo
- `conflitos_sod.csv`: pares de perfis que não podem ser acumulados

## Como rodar

```bash
pip install -r requirements.txt
python src/gerar_dados.py
python src/auditar.py
```

O resultado sai em `output/achados_auditoria.csv`, com severidade e descrição de cada achado, pronto para virar evidência de auditoria ou plano de ação.

## Conceitos de IAM demonstrados

- Ciclo de vida de identidades (o desligamento deveria revogar acessos)
- Princípio do menor privilégio
- Controle de acesso baseado em função (RBAC)
- Segregação de funções (SoD)
- Revisão periódica de acessos (*access review*)

## Tecnologias

Python · pandas
