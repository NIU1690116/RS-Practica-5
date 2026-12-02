\# TASKS.md - Tasks\_app



\## Increment 1: MVP - Creació i Llistat de Tasques

Objectiu: Incorporar noves funcionalitats al mvp per millorar el programa



\### Tasques d'Execució:

- [ ] Tasca 2.1: Actualitzar el model de tasca i la comanda `add` per acceptar i validar l'argument opcional `--due YYYY-MM-DD` i actualitzar els tests (`GS-01`, `GS-05`, `GS-09`).
- [ ] Tasca 2.2: Implementar la comanda `update --id <ID>` que permeti modificar selectivament `--title`, `--subject`, `--due` i `--status`, validant l'existència de l'ID, el format de la data i els valors permesos d'estat, juntament amb els seus tests (`GS-10`, `GS-11`).
- [ ] Tasca 2.3: Implementar la comanda `complete --id <ID>` per canviar l'estat d'una tasca a `"completada"` amb gestió d'error si l'ID no existeix, juntament amb els seus tests (`GS-12`, `GS-13`).
- [ ] Tasca 2.4: Actualitzar la comanda `list` per mostrar `dataLimit` i afegir les etiquetes `[CADUCADA]`  i `[URGENT]` únicament a tasques pendents amb data límit, juntament amb tests deterministes amb data amb mocks (`GS-03`, `GS-14`, `GS-15`, `GS-16`).




