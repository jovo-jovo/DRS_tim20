# Ocena povoljnosti dana za ribolov

Kod: `engine/app/services/fishing_score.py`. Ocena se računa u worker procesu (`submit_task`).

## Parametri i težine (ukupno 100 poena)

| Parametar | Pun broj poena | Pola poena | 0 poena |
|---|---|---|---|
| Vetar (najjači u danu) | **40** za ≤ 10 km/h | **20** za 10–25 km/h | > 25 km/h |
| Temperatura (prosek min i max) | **30** za 10–22 °C | **15** za 5–10 ili 22–28 °C | ostalo |
| Pritisak | **30** za 1010–1025 hPa | **15** za 1000–1010 ili 1025–1035 hPa | ostalo |

Ocena = poeni za vetar + poeni za temperaturu + poeni za pritisak.
Ako neki podatak nedostaje, taj parametar donosi 0 poena.

## Kategorije

| Ocena | Kategorija | Preporuka |
|---|---|---|
| 0–39 | nepovoljni | Loši uslovi za pecanje, bolje odložiti izlazak. |
| 40–69 | umjereni | Prosečni uslovi, ulov je moguć uz malo strpljenja. |
| 70–100 | povoljni | Dobri uslovi za pecanje, vredi krenuti. |

## Zašto ovakve težine

- **Vetar (40):** najviše utiče na sam ribolov. Jak vetar pravi talase, pomera plovak i otežava zabacivanje.
- **Temperatura (30):** riba je najaktivnija na umerenoj temperaturi. Na hladnoći i velikoj vrućini manje se hrani.
- **Pritisak (30):** pri normalnom i stabilnom pritisku riba se ponaša uobičajeno. Nizak pritisak obično znači nevreme.

Opsezi su namerno stepenasti (pun, pola ili nula poena), da bi se lako objasnili i proverili ručno.

## Primer

Dan sa minimumom 4 °C, maksimumom 16 °C, vetrom 15 km/h i pritiskom 1015 hPa:

- temperatura (4 + 16) / 2 = 10 °C, pa 30 poena;
- vetar 15 km/h, pa 20 poena;
- pritisak 1015 hPa, pa 30 poena.

Ukupno **80**, kategorija **povoljni**.
