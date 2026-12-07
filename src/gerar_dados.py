"""
Gera dados FICTÍCIOS para a auditoria de acessos:

- funcionarios.csv : base do RH (quem trabalha na empresa, cargo e situação)
- acessos.csv      : quem tem qual perfil em qual sistema (extraído dos sistemas)
- matriz_rbac.csv  : perfis que cada cargo DEVERIA ter (controle de acesso baseado em função)
- conflitos_sod.csv: pares de perfis que uma mesma pessoa não pode acumular (segregação de funções)

Alguns problemas são inseridos de propósito para a auditoria encontrar.
"""
import random
from pathlib import Path

import pandas as pd

SEMENTE = 3
PASTA = Path(__file__).resolve().parent.parent / "data"

MATRIZ = {
    "analista_financeiro": [("ERP", "consulta_financeira"), ("ERP", "lancar_pagamento"), ("BI", "leitor")],
    "coordenador_financeiro": [("ERP", "aprovar_pagamento"), ("BI", "leitor")],
    "comprador": [("ERP", "cadastrar_fornecedor"), ("ERP", "criar_pedido_compra")],
    "analista_suporte": [("AD", "helpdesk"), ("ITSM", "atendente")],
    "analista_dados": [("BI", "editor"), ("DW", "leitura")],
}

CONFLITOS = [
    ("cadastrar_fornecedor", "aprovar_pagamento", "Quem cadastra fornecedor não pode aprovar pagamento a ele"),
    ("lancar_pagamento", "aprovar_pagamento", "Quem lança o pagamento não pode aprová-lo"),
    ("criar_pedido_compra", "aprovar_pagamento", "Quem cria o pedido de compra não pode aprovar o pagamento"),
]

NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Fábio", "Gabi", "Hugo", "Iara", "João",
         "Karen", "Lucas", "Marina", "Nilo", "Olga", "Paulo", "Rita", "Sérgio", "Tânia", "Vitor"]


def main() -> None:
    rng = random.Random(SEMENTE)
    cargos = list(MATRIZ)

    funcionarios = pd.DataFrame([{
        "matricula": f"M{i:04d}",
        "nome": f"{NOMES[i % len(NOMES)]} {chr(65 + i % 26)}.",
        "cargo": rng.choice(cargos),
        "situacao": "desligado" if rng.random() < 0.1 else "ativo",
    } for i in range(1, 61)])

    # Acessos "corretos": cada pessoa recebe os perfis previstos para o cargo
    acessos = [
        {"usuario": f["matricula"].lower(), "sistema": s, "perfil": p}
        for _, f in funcionarios.iterrows() for s, p in MATRIZ[f["cargo"]]
    ]

    # Problemas inseridos:
    # 1) acessos excessivos (perfil fora do previsto para o cargo)
    for f in funcionarios.sample(6, random_state=SEMENTE).itertuples():
        acessos.append({"usuario": f.matricula.lower(), "sistema": "ERP", "perfil": "aprovar_pagamento"})
    # 2) contas órfãs: usuário no sistema sem correspondência no RH
    for i in range(3):
        acessos.append({"usuario": f"temp_{i}", "sistema": "ERP", "perfil": "consulta_financeira"})

    PASTA.mkdir(exist_ok=True)
    funcionarios.to_csv(PASTA / "funcionarios.csv", index=False)
    pd.DataFrame(acessos).to_csv(PASTA / "acessos.csv", index=False)
    pd.DataFrame([{"cargo": c, "sistema": s, "perfil": p} for c, regras in MATRIZ.items() for s, p in regras]
                 ).to_csv(PASTA / "matriz_rbac.csv", index=False)
    pd.DataFrame(CONFLITOS, columns=["perfil_a", "perfil_b", "regra"]).to_csv(PASTA / "conflitos_sod.csv", index=False)
    print(f"Dados gerados em {PASTA}")


if __name__ == "__main__":
    main()
