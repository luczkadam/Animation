# Choinka ASCII

Animowana, obracająca się choinka 3D narysowana wyłącznie znakami tekstowymi, z padającym śniegiem w tle.

Choinka rośnie od pnia w górę, potem pojawiają się złoty łańcuch, bombki, 170 lampek, gwiazda rozbłyskująca promieniami, prezenty i napis „WESOŁYCH ŚWIĄT” z bieżącym rokiem. Jeden pełny obrót trwa ok. 20 s, po czym animacja zaczyna się od nowa.

## Jak to działa

Choinka to chmura ok. 115 tys. punktów 3D (igły, pień, łańcuch, bombki, lampki, prezenty). W każdej klatce punkty są obracane i rzutowane na siatkę 88 × 74 znaków. Z punktów trafiających do tej samej komórki wygrywa ten najbliżej kamery. Znak dobierany jest według jasności oświetlenia, np. `.` `-` `~` `=` `*` `x` `%` `#` `W` `@`.

Całość to czysty JavaScript i `<canvas>`, bez żadnych bibliotek.

## Sterowanie

| Klawisz | Działanie |
| --- | --- |
| Spacja / kliknięcie / dotknięcie | pauza |
| R | od nowa |

## Pliki

- `index.html`: strona
- `style.css`: wygląd
- `script.js`: budowa sceny, renderowanie i animacja

## Uruchomienie lokalnie
👉 **[Zobacz animację na żywo (GitHub Pages)](https://luczkadam.github.io/Animation/Christmas_Tree/)**


