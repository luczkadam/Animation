import math
import random
import tkinter as tk

# --- KONFIGURACJA WIZUALNA ---
TITLE_TEXT = "100 MAŁYCH RADOŚCI"
WIDTH, HEIGHT = 740, 740
CX, CY = WIDTH // 2, HEIGHT // 2

R_IN = 108        # promień środkowego koła
R_TEXT = 120      # początek promieni tekstu
R_MAX = 345       # zewnętrzny zasięg promieni
INTERVAL = 13     # tempo: 35 = ok. 1,2 s na hasło (wpisz 14, jeśli ma być szybciej)
TICK_MS = 35      # odświeżanie animacji w ms

# Paleta kolorów (od indygo przez róż po złoto)
STOPS = [
    (0.00, (92, 84, 214)),    # indygo
    (0.35, (158, 86, 196)),   # fiolet
    (0.68, (224, 114, 134)),  # ciepły róż
    (1.00, (245, 201, 107)),  # złoto
]

PHRASES = [
    "Pierwszy łyk gorącej kawy rano",
    "Świeżo zmieniona, chłodna pościel",
    "Zapach powietrza tuż po deszczu",
    "Słońce na twarzy w chłodny dzień",
    "Piątkowy wieczór bez budzika",
    "Ulubiona piosenka w radiu",
    "Cisza w domu o świcie",
    "Ciepły prysznic po długim dniu",
    "Zapach świeżo pieczonego chleba",
    "Zielona fala na wszystkich światłach",
    "Długa rozmowa bez patrzenia na zegar",
    "Śmiech aż do łez z bliskimi",
    "Spokojny spacer bez telefonu",
    "Pierwszy dzień wiosny bez kurtki",
    "Dobra książka w deszczowe popołudnie",
    "Wiadomość od kogoś, o kim myślisz",
    "Porządek na biurku przed pracą",
    "Ciepły koc w zimowy wieczór",
    "Smak ulubionego dania z dzieciństwa",
    "Odkrycie nowej, świetnej muzyki",
    "Sobotni poranek bez pośpiechu",
    "Zachód słońca nad wodą",
    "Szczery komplement od nieznajomego",
    "Chwila tylko dla siebie w ciszy",
    "Powrót do domu po udanej podróży",
    "Zapach lasu po letniej burzy",
    "Uczucie po dobrym treningu",
    "Znalezienie pieniędzy w starej kurtce",
    "Nocne niebo pełne gwiazd",
    "Pierwszy śnieg za oknem",
    "Kawa wypita na balkonie w słońcu",
    "Ukończenie zadania odkładanego od dni",
    "Ciepły powiew wiatru letnim wieczorem",
    "Dźwięk deszczu stukającego o parapet",
    "Spotkanie po latach jakby minął dzień",
    "Świeże kwiaty w wazonie na stole",
    "Chwila ulgi po ważnej rozmowie",
    "Wolne miejsce parkingowe pod drzwiami",
    "Zimna woda w upalny dzień",
    "Wspólne gotowanie ulubionej kolacji",
    "Szelest suchych liści pod butami",
    "Pierwszy łyk herbaty z cytryną",
    "Dobra energia od samego rana",
    "Spontaniczny wyjazd za miasto",
    "Film, który zostaje w głowie na dni",
    "Poczucie, że wszystko jest na miejscu",
    "Chwila bez żadnego planu na resztę dnia",
    "Ciepłe światło lampki wieczorem",
    "Uśmiech obcej osoby na ulicy",
    "Zapach świeżo skoszonej trawy",
    "Spokojny oddech po trudnym tygodniu",
    "Otwarte okno w ciepłą noc",
    "Pyszne śniadanie zjedzone powoli",
    "Wspólne oglądanie ulubionego serialu",
    "Niespodziewana dobra wiadomość",
    "Szum fal na pustej plaży",
    "Pierwsza truskawka w sezonie",
    "Czyste auto po wyjściu z myjni",
    "Wygodne dresy po powrocie do domu",
    "Długa jazda autem przy dobrej muzyce",
    "Zapach ulubionych perfum na szaliku",
    "Słońce wpadające rano przez zasłony",
    "Poczucie dumy z małego postępu",
    "Chwila wdzięczności przed snem",
    "Rozmowa, przy której mija cały stres",
    "Świeżo zaparzona matcha lub kakao",
    "Widok gór na horyzoncie",
    "Niedzielne popołudnie bez obowiązków",
    "Zrealizowany cel z listy marzeń",
    "Spokój, gdy nikt niczego nie wymaga",
    "Zapach książki prosto z księgarni",
    "Chłodny wiatr w gorące popołudnie",
    "Pierwszy kęs ciepłego croissanta",
    "Wspomnienie, które wywołuje uśmiech",
    "Cisza w pociągu o wschodzie słońca",
    "Dobrze przespana, pełna noc",
    "Światło świec w spokojny wieczór",
    "Poczucie bezpieczeństwa przy bliskich",
    "Mały prezent dany bez okazji",
    "Dzień, w którym wszystko idzie gładko",
    "Zapach morza jeszcze przed plażą",
    "Chwila zachwytu nad zwykłym niebem",
    "Ulubiony sweter w chłodny poranek",
    "Satysfakcja po posprzątaniu pokoju",
    "Melodia, od której robi się cieplej",
    "Świadomość, że masz obok dobrych ludzi",
    "Pierwszy ciepły wieczór na tarasie",
    "Spokojna głowa przed zaśnięciem",
    "Radość z czyjegoś małego sukcesu",
    "Zwykły dzień, który okazuje się piękny",
    "Zapach cynamonu i pomarańczy zimą",
    "Chwila bez żadnego pośpiechu",
    "Ciepła dłoń kogoś bliskiego",
    "Krótka drzemka w środku dnia",
    "Widok miasta nocą z góry",
    "Poczucie lekkości po podjęciu decyzji",
    "Ulubiony deser po dobrym obiedzie",
    "Śmiech dziecka w domu",
    "Wdzięczność za to, co już masz",
    "Świadomość, że najlepsze trwa teraz."
]


def rgb_to_hex(rgb):
    return f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"


def mix_color(c1, c2, t):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))


def get_palette_color(t, brightness=1.0):
    t = max(0.0, min(1.0, t))
    for i in range(len(STOPS) - 1):
        t0, c0 = STOPS[i]
        t1, c1 = STOPS[i + 1]
        if t0 <= t <= t1:
            local_t = (t - t0) / (t1 - t0)
            col = mix_color(c0, c1, local_t)
            return rgb_to_hex(tuple(c * brightness for c in col))
    return rgb_to_hex(STOPS[-1][1])


class RadialWheelApp:
    def __init__(self, root):
        self.root = root
        self.root.title(TITLE_TEXT)
        self.root.configure(bg="#090717", cursor="none")

        self.cv = tk.Canvas(
            root, width=WIDTH, height=HEIGHT,
            bg="#090717", highlightthickness=0, cursor="none"
        )
        self.cv.pack()

        # Wyśrodkowanie okna w poziomie i ustawienie wysoko w pionie
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        x = (sw - WIDTH) // 2
        y = 25  # odstęp od górnej krawędzi ekranu (mniejsza liczba = wyżej)
        self.root.geometry(f"{WIDTH}x{HEIGHT}+{x}+{y}")

        # Wymuszenie otwarcia okna zawsze na wierzchu (nad VS Code)
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.focus_force()

        # Zamknięcie okna animacji klawiszem Esc
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.n = len(PHRASES)
        self.tick = 0
        self.revealed = 0
        self.spokes = []

        self.draw_background()
        self.create_spokes()
        self.draw_center_dial()
        self.animate()

    def draw_background(self):
        for r in range(R_MAX, R_IN, -15):
            factor = (r - R_IN) / (R_MAX - R_IN)
            shade = mix_color((24, 18, 52), (9, 7, 23), factor)
            self.cv.create_oval(
                CX - r, CY - r, CX + r, CY + r,
                fill=rgb_to_hex(shade), outline=""
            )

        rng = random.Random(42)
        for _ in range(95):
            x = rng.randint(20, WIDTH - 20)
            y = rng.randint(20, HEIGHT - 20)
            if math.hypot(x - CX, y - CY) > R_IN + 16:
                size = rng.choice([1, 1, 2])
                col = rng.choice(["#3b356b", "#5c5499", "#8d82c4"])
                self.cv.create_oval(
                    x, y, x + size, y + size, fill=col, outline=""
                )

        self.cv.create_oval(
            CX - R_MAX - 8, CY - R_MAX - 8,
            CX + R_MAX + 8, CY + R_MAX + 8,
            outline="#26204d", width=1
        )

    def create_spokes(self):
        for i, phrase in enumerate(PHRASES):
            deg_cw = -90.0 + (360.0 / self.n) * i
            rad = math.radians(deg_cw)
            x = CX + R_TEXT * math.cos(rad)
            y = CY + R_TEXT * math.sin(rad)

            item = self.cv.create_text(
                x, y,
                text=phrase,
                anchor="w",
                angle=-deg_cw,
                font=("Consolas", 7),
                fill="#090717",
                state="hidden"
            )
            self.spokes.append((item, i / max(1, self.n - 1)))

    def draw_center_dial(self):
        self.cv.create_oval(
            CX - R_IN, CY - R_IN, CX + R_IN, CY + R_IN,
            fill="#0d0a21", outline="#d4af37", width=1.5
        )
        self.cv.create_text(
            CX, CY - 44,
            text=TITLE_TEXT,
            fill="#b89f5d",
            font=("Georgia", 6, "bold")
        )
        self.center_phrase = self.cv.create_text(
            CX, CY + 2,
            text="",
            fill="#f7e7c4",
            font=("Georgia", 11, "italic"),
            width=175,
            justify="center"
        )
        self.center_counter = self.cv.create_text(
            CX, CY + 52,
            text="",
            fill="#8b7fa8",
            font=("Consolas", 7)
        )

    def animate(self):
        target = min(self.n, (self.tick // INTERVAL) + 1)

        while self.revealed < target:
            idx = self.revealed
            item, progress = self.spokes[idx]
            self.cv.itemconfigure(
                item,
                state="normal",
                fill=get_palette_color(progress, brightness=1.0)
            )
            self.cv.itemconfigure(self.center_phrase, text=PHRASES[idx])
            self.cv.itemconfigure(self.center_counter, text=f"№ {idx + 1}")
            self.revealed += 1

        self.tick += 1
        if self.revealed < self.n:
            self.root.after(TICK_MS, self.animate)


if __name__ == "__main__":
    root = tk.Tk()
    app = RadialWheelApp(root)
    root.mainloop()
