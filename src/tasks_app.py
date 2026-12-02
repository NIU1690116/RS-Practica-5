import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from models import Task

DATA_FILE = Path(
    os.environ.get(
        "TASKS_DATA_FILE",
        Path(__file__).resolve().parent.parent / "data" / "tasks.json",
    )
)

ESTATS_VALIDS = ("pendent", "completada")


def carregar_tasques():
    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text("[]", encoding="utf-8")
        return []
    with DATA_FILE.open("r", encoding="utf-8") as fitxer:
        return [Task.from_dict(registre) for registre in json.load(fitxer)]


def desar_tasques(tasques):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as fitxer:
        json.dump(
            [tasca.to_dict() for tasca in tasques],
            fitxer,
            ensure_ascii=False,
            indent=2,
        )
        fitxer.write("\n")


def validar_data(cadena):
    try:
        data = date.fromisoformat(cadena)
    except (TypeError, ValueError):
        raise ValueError(
            f"format de data invàlid '{cadena}'. "
            "El format ha de ser YYYY-MM-DD."
        )
    if data.isoformat() != cadena:
        raise ValueError(
            f"format de data invàlid '{cadena}'. "
            "El format ha de ser YYYY-MM-DD."
        )
    return data.isoformat()


def validar_estat(estat):
    if estat not in ESTATS_VALIDS:
        raise ValueError(
            f"estat invàlid '{estat}'. Els valors permesos són: "
            f"{', '.join(ESTATS_VALIDS)}."
        )
    return estat


def afegir_tasca(titol, assignatura, data_limit=None):
    if data_limit is not None:
        data_limit = validar_data(data_limit)
    tasques = carregar_tasques()
    identificador = max((tasca.id for tasca in tasques), default=0) + 1
    tasques.append(
        Task(identificador, titol, assignatura, dataLimit=data_limit)
    )
    desar_tasques(tasques)
    print(f"Tasca [ID: {identificador}] creada amb èxit")


def actualitzar_tasca(
    identificador,
    titol=None,
    assignatura=None,
    data_limit=None,
    estat=None,
):
    if (
        titol is None
        and assignatura is None
        and data_limit is None
        and estat is None
    ):
        raise ValueError(
            "cal indicar com a mínim un atribut a modificar."
        )
    if data_limit is not None:
        data_limit = validar_data(data_limit)
    if estat is not None:
        estat = validar_estat(estat)
    tasques = carregar_tasques()
    for tasca in tasques:
        if tasca.id == identificador:
            if titol is not None:
                tasca.titol = titol
            if assignatura is not None:
                tasca.assignatura = assignatura
            if data_limit is not None:
                tasca.dataLimit = data_limit
            if estat is not None:
                tasca.estat = estat
            desar_tasques(tasques)
            print(f"Tasca [ID: {identificador}] actualitzada amb èxit")
            return
    raise ValueError(f"no existeix cap tasca amb ID {identificador}.")


def completar_tasca(identificador):
    tasques = carregar_tasques()
    for tasca in tasques:
        if tasca.id == identificador:
            tasca.estat = "completada"
            desar_tasques(tasques)
            print(f"Tasca [ID: {identificador}] marcada com a completada")
            return
    raise ValueError(f"no existeix cap tasca amb ID {identificador}.")


def obtenir_avui():
    valor = os.environ.get("TASKS_TODAY")
    if valor:
        return date.fromisoformat(valor)
    return date.today()


def avis_tasca(tasca, avui):
    if tasca.estat != "pendent" or not tasca.dataLimit:
        return None
    data_limit = date.fromisoformat(tasca.dataLimit)
    dies = (data_limit - avui).days
    if dies < 0:
        return "caducada"
    if dies <= 7:
        return "urgent"
    return None


def formatar_tasca(tasca, avui):
    linia = (
        f"[{tasca.id}] {tasca.titol} "
        f"({tasca.assignatura}) - estat: {tasca.estat}"
    )
    if tasca.dataLimit:
        linia += f" - data límit: {tasca.dataLimit}"
        avis = avis_tasca(tasca, avui)
        if avis == "caducada":
            linia += " [CADUCADA]"
        elif avis == "urgent":
            linia += " [URGENT]"
    return linia


def calcular_resum(tasques, avui=None):
    if avui is None:
        avui = obtenir_avui()
    resum = {
        "total": len(tasques),
        "pendents": 0,
        "completades": 0,
        "caducades": 0,
        "urgents": 0,
    }
    for tasca in tasques:
        if tasca.estat == "pendent":
            resum["pendents"] += 1
        if tasca.estat == "completada":
            resum["completades"] += 1
        avis = avis_tasca(tasca, avui)
        if avis == "caducada":
            resum["caducades"] += 1
        elif avis == "urgent":
            resum["urgents"] += 1
    return resum


def mostrar_resum(tasques, avui=None):
    resum = calcular_resum(tasques, avui)
    print("Resum de tasques:")
    print(f"- Total: {resum['total']}")
    print(f"- Pendents: {resum['pendents']}")
    print(f"- Completades: {resum['completades']}")
    print(f"- Caducades: {resum['caducades']}")
    print(f"- Urgents: {resum['urgents']}")


def llistar_tasques(
    avui=None, resum=False, assignatura=None, cerca=None
):
    if avui is None:
        avui = obtenir_avui()
    tasques = carregar_tasques()
    if resum:
        mostrar_resum(tasques, avui)
        return
    hi_ha_filtres = assignatura is not None or cerca is not None
    if assignatura is not None:
        tasques = [
            tasca
            for tasca in tasques
            if tasca.assignatura.lower() == assignatura.lower()
        ]
    if cerca is not None:
        tasques = [
            tasca
            for tasca in tasques
            if cerca.lower() in tasca.titol.lower()
        ]
    if not tasques:
        if hi_ha_filtres:
            print(
                "No s'han trobat tasques amb els filtres indicats."
            )
        else:
            print("Registre de tasques buit.")
        return
    for tasca in tasques:
        print(formatar_tasca(tasca, avui))


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Gestor de tasques acadèmiques."
    )
    comandaments = parser.add_subparsers(dest="comandament", required=True)

    afegir = comandaments.add_parser("add", help="Afegeix una tasca nova")
    afegir.add_argument(
        "--title", dest="titol", required=True, help="Títol de la tasca"
    )
    afegir.add_argument(
        "--subject",
        dest="assignatura",
        required=True,
        help="Assignatura de la tasca",
    )
    afegir.add_argument(
        "--due",
        dest="data_limit",
        default=None,
        help="Data límit de la tasca en format YYYY-MM-DD",
    )

    actualitzar = comandaments.add_parser(
        "update", help="Modifica una tasca existent"
    )
    actualitzar.add_argument(
        "--id",
        dest="identificador",
        type=int,
        required=True,
        help="Identificador de la tasca",
    )
    actualitzar.add_argument(
        "--title", dest="titol", default=None, help="Nou títol de la tasca"
    )
    actualitzar.add_argument(
        "--subject",
        dest="assignatura",
        default=None,
        help="Nova assignatura de la tasca",
    )
    actualitzar.add_argument(
        "--due",
        dest="data_limit",
        default=None,
        help="Nova data límit en format YYYY-MM-DD",
    )
    actualitzar.add_argument(
        "--status",
        dest="estat",
        default=None,
        help="Nou estat de la tasca (pendent o completada)",
    )

    completar = comandaments.add_parser(
        "complete", help="Marca una tasca com a completada"
    )
    completar.add_argument(
        "--id",
        dest="identificador",
        type=int,
        required=True,
        help="Identificador de la tasca",
    )

    llistar = comandaments.add_parser(
        "list", help="Mostra totes les tasques"
    )
    llistar.add_argument(
        "--summary",
        dest="resum",
        action="store_true",
        help="Mostra un resum estadístic del registre de tasques",
    )
    llistar.add_argument(
        "--subject",
        dest="assignatura",
        default=None,
        help="Filtra les tasques per assignatura",
    )
    llistar.add_argument(
        "--search",
        dest="cerca",
        default=None,
        help="Filtra les tasques per paraula clau al títol",
    )
    return parser


def main(argv=None):
    arguments = construir_parser().parse_args(argv)
    if arguments.comandament == "add":
        try:
            afegir_tasca(
                arguments.titol, arguments.assignatura, arguments.data_limit
            )
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    elif arguments.comandament == "update":
        try:
            actualitzar_tasca(
                arguments.identificador,
                arguments.titol,
                arguments.assignatura,
                arguments.data_limit,
                arguments.estat,
            )
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    elif arguments.comandament == "complete":
        try:
            completar_tasca(arguments.identificador)
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    elif arguments.comandament == "list":
        llistar_tasques(
            resum=arguments.resum,
            assignatura=arguments.assignatura,
            cerca=arguments.cerca,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
