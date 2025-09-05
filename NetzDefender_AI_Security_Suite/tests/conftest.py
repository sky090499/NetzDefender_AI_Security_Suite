"""
Konfiguration für die Testumgebung
"""
import os
import sys
import pytest
import asyncio
from pathlib import Path

# Füge das Hauptverzeichnis zum Python-Pfad hinzu
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

# Test-Konfiguration
TEST_DATABASE_URL = "sqlite:///:memory:"

# Pytest-Asyncio-Konfiguration
def pytest_configure(config):
    """Pytest-Konfiguration"""
    # Setze Umgebungsvariablen für Tests
    os.environ["TESTING"] = "True"
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL

# Fixture für die Event-Loop
@pytest.fixture
def event_loop():
    """Erstellt eine Event-Loop für asynchrone Tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

# Weitere globale Fixtures können hier hinzugefügt werden
