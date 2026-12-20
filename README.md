# Polish
# AN english in 
https://github.com/maksdziegie-ui/ai-remote-english
# AI Remote                                                                                                                                                                                                                                                 

 
Lokalny asystent dla Raspberry Pi OS / Debiana z Waylandem. Model ogląda zrzut ekranu, układa krótki plan i czeka na zatwierdzenie przed klikaniem lub pisaniem. Obraz i polecenia są wysyłane do lokalnej usługi Ollama.

## Wymagania

- Python 3 z Tkinterem
- Ollama
- model multimodalny, np. `qwen2.5vl:3b` (pierwsze pobranie zajmuje kilka GB)
- `grim` i `ydotool`; uruchomiona usługa `ydotoold`

## Instalacja na Debianie

Zainstaluj dostępny pakiet systemowy:

```bash
sudo apt update
sudo apt install python3-tk grim
curl -fsSL https://ollama.com/install.sh | sh
```

Na tym Raspberry Pi pakietu `ydotool` nie ma w repozytoriach Debiana, więc skompilowałem oficjalną wersję 1.0.4 i zainstalowałem ją w `/usr/local/bin`. Żeby uruchomić sterowanie po restarcie, załaduj moduł `uinput` i włącz usługę użytkownika:

```bash
sudo modprobe uinput
echo uinput | sudo tee /etc/modules-load.d/uinput.conf
ls -l /dev/uinput
systemctl --user enable --now ydotoold.service
ydotool debug
```

Reguła `/etc/udev/rules.d/99-uinput.rules` ustawia dostęp dla grupy `input`. Sprawdź, czy `ls -l /dev/uinput` pokazuje grupę `input` i prawa `crw-rw----`. Źródła i instrukcje są w [oficjalnym projekcie](https://github.com/ReimuNotMoe/ydotool).

Zainstaluj Ollama według instrukcji dla Linuxa na [ollama.com](https://ollama.com/download/linux), a potem pobierz model:

```bash
ollama pull qwen2.5vl:3b
```

Usługa Ollama powinna nasłuchiwać lokalnie pod `127.0.0.1:11434`.

Status daemona sprawdzisz poleceniem:

```bash
systemctl --user status ydotoold
```

## Uruchamianie

W katalogu `ai-remote`:

```bash
python3 main.py
```

Wpisz polecenie po polsku, wybierz **Przygotuj plan**, sprawdź proponowane akcje i zatwierdź je przyciskiem. Po każdym zestawie sprawdź ekran i ponownie przygotuj plan, żeby asystent ocenił aktualny widok.

Przycisk **Wyczyść plan / przerwij** usuwa oczekujące akcje albo zatrzymuje zestaw po bieżącej akcji.

## Ograniczenia

- Model działa na CPU Raspberry Pi, więc odpowiedzi mogą być powolne.
- Interfejs jest w wersji początkowej. Aplikacja obsługuje kliknięcia, wpisywanie tekstu i wybrane klawisze.
- Przed każdym zestawem wymagane jest zatwierdzenie. Nadal sprawdzaj plan i efekt na ekranie.
- Nie wpisuj haseł ani danych poufnych. Zrzuty ekranu trafiają do lokalnego Ollama.
