# AI Remote

> **English version:** [ai-remote-english](https://github.com/maksdziegie-ui/ai-remote-english)

Lokalny agent sterujący pulpitem dla systemu Raspberry Pi OS (Debian z Waylandem). Program wykonuje zrzut ekranu, przekazuje go do lokalnego modelu językowego w celu ułożenia krótkiego planu działań, a następnie czeka na ręczne potwierdzenie użytkownika przed wykonaniem kliknięć czy wpisaniem tekstu.

---

## Szybki start (automatyczny)

Aby nadać uprawnienia i uruchomić skrypt startowy:

```bash
chmod +x start.sh
./start.sh
```

---

## Wymagania

* **Python 3** z biblioteką graficzną `tkinter`
* **Ollama** działająca lokalnie wraz z modelem wizyjnym (np. `qwen2.5vl:3b` – pierwsze pobranie zajmuje kilka GB)
* Narzędzia **`grim`** (zrzuty ekranu pod Waylandem) oraz **`ydotool`** (emulacja myszy i klawiatury z uruchomioną usługą `ydotoold`)

---

## Instalacja na Debianie / Raspberry Pi OS

### 1. Pakiety systemowe i Ollama
Zainstaluj wymagane zależności oraz środowisko Ollama za pomocą terminala:

```bash
sudo apt update
sudo apt install -y python3-tk grim curl
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Konfiguracja `ydotool` i modułu `uinput`
Ponieważ w repozytoriach Debiana na Raspberry Pi brakuje aktualnego pakietu `ydotool`, należy skompilować oficjalną wersję `1.0.4` (lub nowszą) ze źródeł i zainstalować ją w `/usr/local/bin`.

Aby uruchomić sterowanie po restarcie, załaduj moduł `uinput` i sprawdź uprawnienia:

```bash
sudo modprobe uinput
echo "uinput" | sudo tee /etc/modules-load.d/uinput.conf
ls -l /dev/uinput
```

Upewnij się, że reguła `/etc/udev/rules.d/99-uinput.rules` ustawia dostęp dla grupy `input` (polecenie `ls -l /dev/uinput` powinno pokazywać grupę `input` i prawa `crw-rw----`). Następnie włącz usługę użytkownika i sprawdź jej status:

```bash
systemctl --user enable --now ydotoold.service
systemctl --user status ydotoold
```

### 3. Pobranie modelu AI
Upewnij się, że usługa Ollama nasłuchuje lokalnie pod adresem `127.0.0.1:11434`, a następnie pobierz model multimodalny:

```bash
ollama pull qwen2.5vl:3b
```

---

## Uruchamianie ręczne

1. W katalogu `ai-remote` uruchom aplikację:
   ```bash
   python3 main.py
   ```
2. Wpisz polecenie po polsku i wybierz **Przygotuj plan**.
3. Sprawdź proponowane akcje i zatwierdź je przyciskiem. Po każdym zestawie sprawdź ekran i ponownie przygotuj plan, żeby asystent ocenił aktualny widok.
4. Przycisk **Wyczyść plan / przerwij** usuwa oczekujące akcje albo zatrzymuje zestaw po bieżącej akcji.

---

## Ograniczenia i bezpieczeństwo

* **Wydajność:** Model działa na CPU Raspberry Pi, więc odpowiedzi mogą być powolne.
* **Wersja początkowa:** Aplikacja obsługuje podstawowe kliknięcia, wpisywanie tekstu i wybrane klawisze.
* **Zatwierdzanie kroków:** Przed każdym zestawem wymagane jest potwierdzenie – zawsze sprawdzaj plan i efekt na ekranie.
* **Prywatność:** Nie wpisuj haseł ani danych poufnych. Zrzuty ekranu trafiają do lokalnego serwera Ollama.
