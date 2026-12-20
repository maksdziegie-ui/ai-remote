#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "=== Sprawdzanie usług ==="

if ! systemctl is-active --quiet ollama; then
    echo "Uruchamianie usługi ollama..."
    sudo systemctl start ollama || echo "Ostrzeżenie: nie udało się uruchomić ollama"
fi

if systemctl --user list-unit-files | grep -q ydotoold.service; then
    if ! systemctl --user is-active --quiet ydotoold.service; then
        echo "Uruchamianie usługi ydotoold..."
        systemctl --user start ydotoold.service
    fi
fi

IP=$(hostname -I | awk '{print $1}')

echo "=========================================="
echo "Panel monitorowania uruchomiony!"
echo "Otwórz w przeglądarce:"
echo "  - Lokalnie:  http://localhost:8080"
echo "  - W sieci:   http://${IP}:8080"
echo "Aby zatrzymać, naciśnij Ctrl+C"
echo "=========================================="

python3 monitor.py
