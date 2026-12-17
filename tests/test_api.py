from app.ingestion import ingest_csv


def test_csv_to_arsenal_end_to_end(conn, client, make_row, write_csv):
    path = write_csv([
        make_row(pitch_number="1"),
        make_row(pitch_number="2"),
        make_row(pitch_number="3", pitch_type="SL", pitch_name="Slider"),
    ])
    assert ingest_csv(conn, path) == 3

    response = client.get("/pitchers/100/arsenal")

    assert response.status_code == 200
    assert response.json() == {
        "player_id": 100,
        "full_name": "Doe, John",
        "total_pitches": 3,
        "arsenal": [
            {"pitch_type": "FF", "pitch_name": "4-Seam Fastball", "pitches": 2, "mix_pct": 66.7},
            {"pitch_type": "SL", "pitch_name": "Slider", "pitches": 1, "mix_pct": 33.3},
        ],
    }


def test_unknown_pitcher_returns_404(client):
    assert client.get("/pitchers/999/arsenal").status_code == 404