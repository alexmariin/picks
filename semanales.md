# Picks de la semana

Decisión del usuario del 14/12/2026. Dos apuestas por semana, aparte de las sencillas:

- **Pick entre semana** (`"tipo": "entre"`): lo publica la rutina de la mañana **el lunes**. Patas de partidos de **lunes a jueves** de esa semana (Champions, Europa, Conference, Copa, selecciones…).
- **Pick del finde** (`"tipo": "finde"`): lo publica la rutina de la mañana **el viernes**. Patas de partidos de **viernes a domingo**.

Van al 1 % de la banca (lo calcula la web). El usuario las juega a mano en bet365.

## Por qué así

En la simulación con las 5 semanas que había (12/11 a 13/12), juntar los picks que **la casa veía más seguros** (cuota más baja) ganó 3 de 5. Juntar los que yo veía más probables ganó 0 de 5. La casa elige mejor qué es lo más seguro: aquí se manda la cuota, no mi prob.

## Cómo se elige

1. Repasa TODOS los partidos de esos días de las ligas y copas que seguimos (no solo los picks publicados).
2. De cada partido, mira solo los mercados de la **lista cerrada** (regla dura 21 de aprendizaje.md): gana o empate, «X gana», menos de 2,5 goles, córners: más, remates a puerta del equipo: más.
3. Quédate con las selecciones que **la casa ve más seguras**: cuota entre **1,15 y 1,50**. Ordénalas de cuota más baja a más alta.
4. Ve cogiendo de la más baja hacia arriba, descartando las que tu análisis vea peligrosas (bajas del favorito, rotaciones de copa, rival que se encierra, partido sin nada en juego para el favorito), hasta que la cuota total llegue a **2,00** (entre 1,80 y 3,00). De **2 a 5 patas**, todas de **partidos distintos**.
5. Cada pata con prob **0,75 o más** según tu análisis. Si no llegas a 0,75 en ninguna, ese partido no entra.
6. Si no hay patas suficientes, **no hay pick esa semana** («semanales» no se toca) y se dice en el resumen. Mejor no jugar que forzar.
7. «X gana» lleva `checks.cuota_gana_o_empate` y prob 0,75 o más, como en la regla 21. En una pata del pick de la semana el «gana» se puede jugar aunque el gana o empate pague menos de 1,25.

## Formato

Archivo `data/semanales.json`: `{"semanales": [ ... ]}`. Añade la nueva al final; no toques las anteriores.

```json
{
  "id": "2026-12-18-finde",
  "tipo": "finde",
  "publicado": "2026-12-18",
  "desde": "2026-12-18",
  "hasta": "2026-12-20",
  "titulo": "Pick del finde",
  "nota": "Una frase: qué partidos lleva y por qué.",
  "patas": [
    { "id": "rma-osa", "fecha": "2026-12-19", "hora": "21:00", "competicion": "LaLiga", "local": "Real Madrid", "visitante": "Osasuna",
      "seleccion": "Real Madrid gana", "mercado": "1X2", "cuota": 1.22, "prob": 0.82, "motivo": "…", "riesgo": "…", "alternativa": "…",
      "checks": { "bajas": "…", "faltan_9_o_creador": "ninguno", "favorito_bajas_3_o_mas": false, "copa_con_rotacion": false, "cuota_gana_o_empate": 1.04 } }
  ]
}
```

- `desde` y `hasta`: el primer y el último día con patas (entre: lunes a jueves; finde: viernes a domingo, de la misma semana).
- Cada pata es un pick completo, con su `fecha` y su bloque `checks` (mismos campos que los picks del día; `obligado_a_ganar` en «menos de 2,5»).
- La cuota es la de bet365 si la tienes; si no, la mediana del mercado (y dilo en `nota`).

Antes de publicar: `python3 revisar.py --semanales data/semanales.json` tiene que dar REVISION_OK.

## Resultados

La rutina de medianoche anota cada pata cuando su partido termina (`resultado`, `marcador` y, en córners y remates, `dato`), igual que un pick. La web calcula sola si se ganó.
