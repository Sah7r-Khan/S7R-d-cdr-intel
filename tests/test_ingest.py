from cdr_intel.ingest import aggregate_edges, parse_csv


def test_parse_and_aggregate(tmp_path):
    f = tmp_path / "c.csv"
    f.write_text("caller,receiver,duration,started_at,tower_id\n"
                 "03001111111,03002222222,10,,T1\n"
                 "03001111111,03002222222,20,,T1\n"
                 "bad,03002222222,5,,T1\n"
                 "03003333333,03004444444,-4,,T2\n")
    records, result = parse_csv(f)
    assert result.accepted == 2 and result.rejected == 2
    assert result.errors[0].startswith("line 4")
    edges = aggregate_edges(records)
    assert edges == [{"caller": "03001111111", "receiver": "03002222222", "count": 2, "total": 30}]


def test_missing_columns(tmp_path):
    f = tmp_path / "c.csv"
    f.write_text("caller,receiver\n03001111111,03002222222\n")
    import pytest
    with pytest.raises(ValueError):
        parse_csv(f)


def test_sample_file_is_valid():
    records, result = parse_csv("data/sample_cdr.csv")
    assert result.rejected == 0 and len(records) == 5
