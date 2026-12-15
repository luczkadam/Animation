# 🌃 Warsaw at Night (Warszawa Nocą)

Interaktywna animacja nocnej panoramy Warszawy stworzona w czystym Pythonie oraz przeportowana do HTML5 Canvas, aby działało bezpośrednio w przeglądarce.

👉 **[Zobacz animację na żywo (GitHub Pages)](https://luczkadam.github.io/Animation/Warsaw_Night/)**

## Co przedstawia animacja?
* **Architektura Warszawy:** Varso Tower, Pałac Kultury i Nauki, Złota 44, Warsaw Spire, Most Świętokrzyski, PGE Narodowy, Stare Miasto oraz Zamek Królewski.
* **Detale i animacja:** Migoczące okna i światła lotnicze, odbicia w Wiśle, fajerwerki oraz autobus ZTM przejeżdżający przez most.
* **Zapowiedzi obiektów:** Gdy autobus mija kolejny budynek, nad jego szczytem pojawia się nazwa obiektu, a w wersji Pythonowej rozlega się dwutonowy gong autobusowy.

## Zawartość folderu
* `index.html` wersja webowa (HTML5 Canvas + JavaScript) działająca płynnie w 60 FPS w nieskończonej pętli.
* `warsaw3.py` wersja desktopowa napisana w standardowej bibliotece `turtle` z generowanym dźwiękiem gongu (`wave` + `winsound`).
* `warsaw-start.py` skrypt pomocniczy automatyzujący przewijanie kodu w VS Code i start animacji podczas nagrywania wideo.
