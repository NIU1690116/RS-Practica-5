# SPECIFICATIONS.md — Sistema Tasks_app (v1.0)

## 1. Visió General
Tasks_app és una eina CLI lleugera per ajudar als estudiants a gestionar les seves tasques acadèmiques diàries.

## 2. User Stories (Històries d'Usuari)
- **US-01:** Com a estudiant, vull afegir una tasca amb títol, assignatura i opcionalment una data límit per recordar les meves entregues i deures.
- **US-02:** Com a estudiant, vull veure la llista de tasques registrades amb avisos visuals de caducitat i urgència per prioritzar i organitzar el meu temps.
- **US-03:** Com a estudiant, vull modificar qualsevol atribut d'una tasca existent a partir del seu identificador (`ID`) per corregir errors o actualitzar dades sense haver-la de tornar a crear.
- **US-04:** Com a estudiant, vull marcar una tasca com a completada a partir del seu identificador (`ID`) per fer seguiment del meu progrés i distingir-la de les tasques pendents.


## 3. Model de Dades (Mermaid)
```mermaid
classDiagram
    class Tasca {
        +int id
        +string títol
        +string assignatura
        +string estat
        +string dataLimit
    }
```

## 4. Requisits
- RF-01 : El sistema tasks_app ha de guardar les tasques en un fitxer JSON de persistència local.
- RF-02 : Si el fitxer `data/tasks.json` no existeix, el sistema tasks_app ha de crear `data/tasks.json`  inicialitzat amb una llista JSON buida ([])
- RF-03 : El sistema tasks_app ha de proveir a l'estudiant la capacitat de crear una nova tasca amb estat 'pendent' mitjançant el comandament add --title <títol> --subject <assignatura> --data <data>.
- RF-04: El sistema tasks_app ha de proveir a l’estudiant la capacitat de visualitzar totes les tasques registrades (incloent-hi el seu ID, títol, assignatura, estat i data limit) mitjançant el comandament list.
- RF-05: El sistema tasks_app ha de permetre a l'estudiant modificar qualsevol atribut d'una tasca existent  identificant-la mitjançant: update --id <ID> [atributs...]. Ha de requerir com a mínim un atribut a modificar i preservar la resta d'atributs no indicats.
- RF-06: Si en executar update o complete l'identificador --id <ID> no correspon a cap tasca existent, el sistema ha d'informar de l'error sense modificar data/tasks.json i finalitzar amb un codi de sortida diferent de zero.
- RF-07: El sistema tasks_app ha de permetre a l'estudiant marcar una tasca existent com a completada  mitjançant: comandament complete --id <ID>.
- RF-08: El sistema tasks_app ha de permetre a l'estudiant visualitzar totes les tasques registrades mitjançant: comandament list.
- RF-09: En executar list, per a cada tasca amb estat "pendent" i dataLimit definida, el sistema ha d'afegir els indicadors de [caducada] o [urgent] segons si la data actual supera la data limit o si la data actual es 7 dies o menys abans de la data limit. Si l'estat es completada no s'ha d'indicar res més.

## 5. Criteris d’acceptació i proves (Gherkin scenarios)
- GS-01: Creació correcta d'una tasca
  Atès que la base de dades JSON no conté encara tasques
  quan l’estudiant executa `python src/tasks_app.py add --title 'Pràctica 1' --subject 'RS' --data 12/12/2026
  aleshores el sistema confirma `Tasca [ID: 1] creada amb èxit`
  i la tasca queda registrada al fitxer `data/tasks.json`.

- GS-02: Llistat de tasques quan `data/tasks.json` no conté registres 
  Atès que la base de dades JSON no conté encara tasques
  quan l’estudiant executa `python src/tasks_app.py list`
  aleshores el sistema mostra `Registre de tasques buit.` 

- GS-03: Llistat de tasques quan data/tasks.json conté registres
  Atès que el fitxer `data/tasks.json` conté les següents tasques:
    | id | títol          | assignatura | estat   | data limit |
    | 1  | Pràctica 1     | RS          | pendent | 12/12/2026 |
    | 2  | Examen parcial | SO          | pendent | 15/12/2026 |
  quan l’estudiant executa `python src/tasks_app.py list`
  aleshores el sistema mostra per pantalla:
    "[1] Pràctica 1 (RS) - estat: pendent - data limit: 12/12/2026"
    "[2] Examen parcial (SO) - estat: pendent - data limit: 15/12/2026"

    "[1] Pràctica 1 (RS) - estat: pendent"
    "[2] Examen parcial (SO) - estat: pendent".

- GS-04: Creació automàtica del fitxer JSON quan no existeix
  Atès que el fitxer data/tasks.json no existeix prèviament
  quan l’estudiant executa python src/tasks_app.py list
  aleshores el sistema crea el fitxer data/tasks.json amb el contingut [] i mostra Registre de tasques buit.

- GS-05: Assignació incremental d'ID en afegir múltiples tasques
  Atès que el fitxer data/tasks.json ja conté la tasca:
    | id | títol      | assignatura | estat   |
    | 1  | Pràctica 1 | RS          | pendent |
  quan l’estudiant executa python src/tasks_app.py add --title 'Laboratori 2' --subject 'BD'
  aleshores el sistema confirma Tasca [ID: 2] creada amb èxit
  i el fitxer data/tasks.json conté ambdues tasques preservant la primera.

- GS-06: Nou ID quan l'ID més alt existent no és correlatiu
  Atès que el fitxer data/tasks.json conté les tasques amb ID 1 i 5
  quan l’estudiant executa python src/tasks_app.py add --title 'Treball final' --subject 'PW'
  aleshores el sistema assigna l'ID 6 a la nova tasca
  i confirma Tasca [ID: 6] creada amb èxit.

- GS-07: Error en crear una tasca sense arguments obligatoris
  Atès que l’estudiant executa python src/tasks_app.py add --title 'Pràctica sense assignatura' quan el sistema processa els arguments aleshores finalitza amb un codi de sortida diferent de zero
  i no modifica ni corromp el fitxer data/tasks.json.

- GS-08: Gestió de fitxer JSON mal format o corrupte
  Atès que el fitxer data/tasks.json conté JSON no vàlid (per exemple {json_invalid) quan l’estudiant executa python src/tasks_app.py list aleshores el sistema informa d'un error de lectura/format i finalitza amb un codi de sortida diferent de zero.

- GS-09: Error en indicar una data límit amb format invàlid
  Atès que l'estudiant executa python3 src/tasks_app.py add --title "Pràctica 2" --subject "RS" --due 12/12/2026
  Quan el sistema valida el paràmetre --due
  Aleshores mostra un missatge d'error indicant que el format ha de ser YYYY-MM-DD
  I finalitza amb un codi de sortida diferent de zero sense modificar data/tasks.json.

- GS-10: Modificació dels atributs d'una tasca existent
    Atès que el fitxer data/tasks.json conté la tasca:
    | id | títol      | assignatura | estat   | dataLimit  |
    | 1  | Pràctica 1 | RS          | pendent | 2026-12-10 |
    Quan l'estudiant executa python3 src/tasks_app.py update --id 1 --title "Pràctica 1 (corregida)" --due 2026-12-18
    Aleshores el sistema confirma Tasca [ID: 1] actualitzada amb èxit
    I el fitxer data/tasks.json desa el títol "Pràctica 1 (corregida)" i dataLimit "2026-12-18", preservant l'assignatura "RS" i l'estat "pendent".

- GS-11: Error en modificar una tasca amb un ID inexistent
    Atès que el fitxer data/tasks.json no conté cap tasca amb ID 99
    Quan l'estudiant executa python3 src/tasks_app.py update --id 99 --title "Nou títol"
    Aleshores el sistema mostra un missatge indicant que no existeix cap tasca amb ID 99
    I finalitza amb un codi de sortida diferent de zero sense modificar data/tasks.json.

- GS-12: Marcar una tasca pendent com a completada
    Atès que el fitxer data/tasks.json conté la tasca:
    | id | títol      | assignatura | estat   | dataLimit  |
    | 1  | Pràctica 1 | RS          | pendent | 2026-12-10 |
    Quan l'estudiant executa python3 src/tasks_app.py complete --id 1
    Aleshores el sistema confirma Tasca [ID: 1] marcada com a completada
    I el fitxer data/tasks.json actualitza l'atribut estat de la tasca 1 a "completada".

- GS-13: Error en completar una tasca amb un ID inexistent
    Atès que el fitxer data/tasks.json no conté cap tasca amb ID 42
    Quan l'estudiant executa python3 src/tasks_app.py complete --id 42
    Aleshores el sistema mostra un missatge indicant que no existeix cap tasca amb ID 42
    I finalitza amb un codi de sortida diferent de zero sense modificar data/tasks.json.

 - GS-14: Llistat amb etiqueta [CADUCADA] per a tasques pendents vençudes
    Atès que la data actual del sistema és 2026-12-10
    I el fitxer data/tasks.json conté la tasca:
    | id | títol     | assignatura | estat   | dataLimit  |
    | 1  | Entrega 1 | BD          | pendent | 2026-12-09 |
    Quan l'estudiant executa python3 src/tasks_app.py list
    Aleshores el sistema mostra la tasca amb l'etiqueta [CADUCADA]:
    Plaintext
    [1] Entrega 1 (BD) - estat: pendent - data límit: 2026-12-09 [CADUCADA]

- GS-15: Llistat amb etiqueta [URGENT] per a tasques pendents que caduquen en menys de 7 dies
    Atès que la data actual del sistema és 2026-12-10
    I el fitxer data/tasks.json conté la tasca:
    | id | títol       | assignatura | estat   | dataLimit  |
    | 2  | Memòria TQS | TQS         | pendent | 2026-12-16 |
    Quan l'estudiant executa python3 src/tasks_app.py list
    Aleshores el sistema mostra la tasca amb l'etiqueta [URGENT]:
    Plaintext
    [2] Memòria TQS (TQS) - estat: pendent - data límit: 2026-12-16 [URGENT]

- GS-16: Les tasques completades no mostren [CADUCADA] ni [URGENT]
    Atès que la data actual del sistema és 2026-12-10
    I el fitxer data/tasks.json conté les tasques:
    | id | títol       | assignatura | estat      | dataLimit  |
    | 1  | Entrega 1   | BD          | completada | 2026-12-01 |
    | 2  | Memòria TQS | TQS         | completada | 2026-12-12 |
    Quan l'estudiant executa python3 src/tasks_app.py list
    Aleshores el sistema mostra ambdues tasques sense les etiquetes [CADUCADA] ni [URGENT]:
    Plaintext
    [1] Entrega 1 (BD) - estat: completada - data límit: 2026-12-01
    [2] Memòria TQS (TQS) - estat: completada - data límit: 2026-12-12