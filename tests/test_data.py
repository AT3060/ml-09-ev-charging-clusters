import pytest

from chargers.data import read_register

HEADER = (
    "Ladeeinrichtungs-ID;Betreiber;Art der Ladeeinrichtung;Anzahl Ladepunkte;"
    "Nennleistung Ladeeinrichtung [kW];Inbetriebnahmedatum;Postleitzahl;Ort;Bundesland;Breitengrad;"
    "Längengrad;Nennleistung Stecker1;Nennleistung Stecker2"
)
ROWS = [
    "1;Stadtwerke;Normalladeeinrichtung;2;22;11.01.2020;49074;Osnabrück;Niedersachsen;52,2799;8,0472;22;22",
    "2;Müller;Schnellladeeinrichtung;2;150,5;01.12.2026;1067;Dresden;Sachsen;51,0504;13,7373;22; 50;150,5",
    "3;Ohne Ort;Normalladeeinrichtung;1;11;01.12.2026;10115;Berlin;Berlin;;;11;",
]
# Row 2 has two values in one cell, so the cell is in quotes
TEXT = "\r\n".join(["Ladesäulenregister;;", "Hinweis;;", HEADER, *ROWS]).replace(";22; 50;", ';"22; 50";')


@pytest.mark.parametrize("encoding", ["utf-8-sig", "cp1252"])
def test_reads_both_encodings_and_skips_the_notes(encoding):
    table = read_register(TEXT.encode(encoding))
    assert table["city"].tolist() == ["Osnabrück", "Dresden"]  # the row without coordinates is dropped
    assert table["operator"][1] == "Müller"


def test_numbers_dates_and_postcodes():
    table = read_register(TEXT.encode("cp1252"))
    assert table["lat"][0] == 52.2799
    assert table["kw"][1] == 150.5
    assert table["postcode"][1] == "01067"  # the missing zero is added
    assert table["start"][0].year == 2020
    assert table["fast"].tolist() == [0, 1]


def test_strongest_plug_uses_all_values_in_a_cell():
    table = read_register(TEXT.replace("150,5\r\n", "40\r\n").encode("cp1252"))
    assert table["max_plug_kw"].tolist() == [22, 50]
