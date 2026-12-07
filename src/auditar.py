"""
Revisão automatizada de acessos (IAM).

Cruza a base do RH, os acessos existentes nos sistemas, a matriz de perfis por
cargo (RBAC) e as regras de segregação de funções (SoD) para encontrar:

  - ALTA  : acesso ativo de pessoa desligada
  - ALTA  : conta órfã (usuário sem correspondência no RH)
  - ALTA  : conflito de segregação de funções
  - MÉDIA : acesso excessivo (perfil fora do previsto para o cargo)

Uso:
    python src/auditar.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"


def carregar() -> dict[str, pd.DataFrame]:
    rh = pd.read_csv(DADOS / "funcionarios.csv")
    rh["usuario"] = rh["matricula"].str.lower()   # regra de formação do login a partir da matrícula
    return {
        "rh": rh,
        "acessos": pd.read_csv(DADOS / "acessos.csv"),
        "matriz": pd.read_csv(DADOS / "matriz_rbac.csv"),
        "sod": pd.read_csv(DADOS / "conflitos_sod.csv"),
    }


def auditar(d: dict[str, pd.DataFrame]) -> pd.DataFrame:
    acessos = d["acessos"].merge(d["rh"], on="usuario", how="left", indicator=True)
    achados = []

    # 1) Contas órfãs: existem no sistema, mas não no RH
    for r in acessos[acessos["_merge"] == "left_only"].itertuples():
        achados.append(("ALTA", "conta_orfa", r.usuario, r.sistema, r.perfil,
                        "Usuário sem correspondência na base do RH"))

    # 2) Desligados com acesso ativo
    for r in acessos[acessos["situacao"] == "desligado"].itertuples():
        achados.append(("ALTA", "desligado_com_acesso", r.usuario, r.sistema, r.perfil,
                        "Acesso não revogado no desligamento"))

    # 3) Acesso excessivo: o par (cargo, sistema, perfil) não existe na matriz
    ativos = acessos[acessos["situacao"] == "ativo"]
    cruzado = ativos.merge(d["matriz"], on=["cargo", "sistema", "perfil"], how="left", indicator="na_matriz")
    for r in cruzado[cruzado["na_matriz"] == "left_only"].itertuples():
        achados.append(("MÉDIA", "acesso_excessivo", r.usuario, r.sistema, r.perfil,
                        f"Perfil não previsto para o cargo '{r.cargo}'"))

    # 4) Conflitos de SoD: a mesma pessoa tem os dois perfis de um par proibido
    perfis_por_usuario = d["acessos"].groupby("usuario")["perfil"].apply(set)
    for regra in d["sod"].itertuples():
        for usuario, perfis in perfis_por_usuario.items():
            if regra.perfil_a in perfis and regra.perfil_b in perfis:
                achados.append(("ALTA", "conflito_sod", usuario, "ERP",
                                f"{regra.perfil_a} + {regra.perfil_b}", regra.regra))

    colunas = ["severidade", "tipo", "usuario", "sistema", "perfil", "descricao"]
    return pd.DataFrame(achados, columns=colunas).sort_values(["severidade", "tipo", "usuario"])


def main() -> None:
    resultado = auditar(carregar())
    saida = RAIZ / "output"
    saida.mkdir(exist_ok=True)
    resultado.to_csv(saida / "achados_auditoria.csv", index=False)

    print("Achados por tipo e severidade:\n")
    print(resultado.groupby(["severidade", "tipo"]).size().to_string())
    print(f"\nTotal: {len(resultado)} achados -> {saida / 'achados_auditoria.csv'}")


if __name__ == "__main__":
    main()
