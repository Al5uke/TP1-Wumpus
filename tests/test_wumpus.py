import subprocess
import sys
import pytest
from pathlib import Path

ROOT = Path(__file__).parent.parent
MAIN = ROOT / "main.py"


def run(carte: str):
    result = subprocess.run(
        [sys.executable, str(MAIN), str(ROOT / carte)],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip(), result.returncode


# Sorties attendues capturées depuis la solution de référence
EXPECTED: dict[str, str] = {
    "carte.txt":  "bdbshghq",
    "carte2.txt": "bshq",
    "carte3.txt": "bdddddhdsbggggghgq",
    "carte4.txt": "bdbddbbdshghgghhgq",
    "carte5.txt": "dddbbbshhhgggq",
    "carte6.txt": "bbdbbddddddbbsgggggghhhhghhq",
    "carte7.txt": "bbdddddsggghhggq",
}

VALID_CHARS = set("hbgdHBGDs")


@pytest.mark.parametrize("carte,expected", EXPECTED.items())
def test_chemin_optimal(carte: str, expected: str):
    """Le programme retourne exactement le chemin optimal connu."""
    out, code = run(carte)
    assert code == 0, f"Le programme a planté sur {carte}"
    assert out == expected, f"{carte}: attendu '{expected}', obtenu '{out}'"


@pytest.mark.parametrize("carte", EXPECTED)
def test_format_sortie(carte: str):
    """La sortie respecte le format : <actions>s<actions>q."""
    out, code = run(carte)
    assert code == 0
    assert out.endswith("q"), "La sortie doit se terminer par 'q'"
    assert out.count("s") == 1, "La sortie doit contenir exactement un 's'"
    body = out[:-1]  # sans le 'q' final
    assert all(c in VALID_CHARS for c in body), f"Caractère invalide dans '{body}'"


def test_fichier_inexistant():
    """Le programme doit échouer proprement si le fichier n'existe pas."""
    _, code = run("inexistant.txt")
    assert code != 0


def test_usage_sans_argument():
    """Le programme doit échouer si aucun argument n'est fourni."""
    result = subprocess.run(
        [sys.executable, str(MAIN)],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
