"""Download the charging station register and turn it into a small, clean table.

Source: Bundesnetzagentur.de, Ladesäulenregister, CC BY 4.0

Create the table with: python -m chargers.data
"""

import io
from pathlib import Path

import pandas as pd
import requests

URL = (
    "https://data.bundesnetzagentur.de/Bundesnetzagentur/DE/Fachthemen/ElektrizitaetundGas/"
    "E-Mobilitaet/Ladesaeulenregister_BNetzA_2026-12-08.csv"
)
PAGE = (
    "https://www.bundesnetzagentur.de/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/"
    "Ladesaeulenkarte/start.html"
)
TABLE = Path("data/stations.csv.gz")

COLUMNS = {
    "Ladeeinrichtungs-ID": "id",
    "Betreiber": "operator",
    "Art der Ladeeinrichtung": "kind",
    "Anzahl Ladepunkte": "points",
    "Nennleistung Ladeeinrichtung [kW]": "kw",
    "Inbetriebnahmedatum": "start",
    "Postleitzahl": "postcode",
    "Ort": "city",
    "Bundesland": "state",
    "Breitengrad": "lat",
    "Längengrad": "lon",
}


def to_number(column):
    """Turn German numbers such as '48,45' into 48.45."""
    return pd.to_numeric(column.str.strip().str.replace(",", "."), errors="coerce")


def read_register(content):
    """Read the original CSV file (bytes) and return a clean table."""
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("cp1252", errors="replace")
    # Some lines with notes come before the real header
    start = text.index("Ladeeinrichtungs-ID;")
    raw = pd.read_csv(io.StringIO(text[start:]), sep=";", dtype=str)

    table = raw[list(COLUMNS)].rename(columns=COLUMNS)
    for name in ["points", "kw", "lat", "lon"]:
        table[name] = to_number(table[name])
    table["start"] = pd.to_datetime(table["start"], format="%d.%m.%Y", errors="coerce")
    table["postcode"] = table["postcode"].str.strip().str.zfill(5)
    table["fast"] = table.pop("kind").str.startswith("Schnell").astype(int)

    # Strongest plug of the station. One cell can contain several values: "22; 50"
    plugs = raw.filter(regex=r"^Nennleistung Stecker\d")
    values = [
        to_number(part) for name in plugs for _, part in plugs[name].str.split(";", expand=True).items()
    ]
    table["max_plug_kw"] = pd.concat(values, axis=1).max(axis=1)
    return table.dropna(subset=["points", "kw", "lat", "lon", "start", "max_plug_kw"]).reset_index(drop=True)


def build(url=URL, folder="data/raw"):
    """Download the register once and save the small table."""
    raw_file = Path(folder) / url.rsplit("/", 1)[-1]
    if not raw_file.exists():
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=300)
        if not response.ok or b"Ladeeinrichtungs-ID" not in response.content:
            raise SystemExit(
                f"Download failed (status {response.status_code}).\n"
                f"Please download the CSV file in the browser: {PAGE}\nand save it as: {raw_file}"
            )
        raw_file.parent.mkdir(parents=True, exist_ok=True)
        raw_file.write_bytes(response.content)
    table = read_register(raw_file.read_bytes())
    TABLE.parent.mkdir(exist_ok=True)
    table.to_csv(TABLE, index=False, compression={"method": "gzip", "mtime": 0})
    return table


def load(path=TABLE):
    """Load the small table."""
    return pd.read_csv(path, dtype={"id": str, "postcode": str}, parse_dates=["start"])


if __name__ == "__main__":
    stations = build()
    print(f"{len(stations):,} stations with {stations['points'].sum():,.0f} charging points saved in {TABLE}")
