# Polish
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
# English
# AI Remote

A local assistant for Raspberry Pi OS / Debian running Wayland. The model analyzes a screenshot, formulates a brief plan, and waits for your approval before performing any clicks or keystrokes. Images and commands are sent to a local Ollama service.

## Requirements

- Python 3 with Tkinter
- Ollama
- A multimodal model, e.g., `qwen2.5vl:3b` (the initial download is several GB in size)
- `grim` and `ydotool`; the `ydotoold` service must be running

## Installation on Debian

Install the available system package:

```bash
sudo apt update
sudo apt install python3-tk grim
```

On the Raspberry Pi, the `ydotool` package is not available in the Debian repositories; therefore, I compiled the official version 1.0.4 and installed it to `/usr/local/bin`. To enable control after a reboot, load the `uinput` module and activate the user service:

```bash
sudo modprobe uinput
echo uinput | sudo tee /etc/modules-load.d/uinput.conf
ls -l /dev/uinput
systemctl --user enable --now ydotoold.service
ydotool debug
```

The rule file `/etc/udev/rules.d/99-uinput.rules` grants access to the `input` group. Verify that `ls -l /dev/uinput` shows the `input` group and permissions set to `crw-rw----`. Source code and instructions can be found in the [official project repository](https://github.com/ReimuNotMoe/ydotool). Install Ollama by following the Linux instructions at [ollama.com](https://ollama.com/download/linux), then download the model:

```bash
ollama pull qwen2.5vl:3b
```

The Ollama service should be listening locally at `127.0.0.1:11434`.

You can check the daemon's status with the following command:

```bash
systemctl --user status ydotoold
```

## Running the application

In the `ai-remote` directory, run:

```bash
python3 main.py
```

Enter a command in Polish, select **Prepare plan**, review the proposed actions, and confirm them by clicking the button. After each set of actions, check the screen and generate a new plan so the assistant can evaluate the current view.

The **Clear plan / abort** button removes pending actions or stops the sequence after the current action is completed.

## Limitations

- The model runs on the Raspberry Pi's CPU, so responses may be slow.
- The interface is in an early stage of development. The application supports mouse clicks, text input, and specific key presses.
- You must provide confirmation before each set of actions. Always review the plan and the resulting changes on the screen.
- Do not enter passwords or sensitive data. Screenshots are sent to the local Ollama instance.

