import pytest

from data_io.sto_reader import read_sto

STO = """Test
version=1
nRows={nrows}
nColumns=3
inDegrees=no
endheader
time\ta\tb
0.0\t1.0\t10.0
0.5\t2.0\t20.0
1.0\t3.0\t30.0
"""


def test_reads_columns_and_header(tmp_path):
    p = tmp_path / "x.sto"
    p.write_text(STO.format(nrows=3))
    df, h = read_sto(p)
    assert list(df.columns) == ["time", "a", "b"]
    assert df.shape == (3, 3)
    assert h["inDegrees"] == "no"
    assert df.b.iloc[-1] == 30.0


def test_truncated_file_raises(tmp_path):
    p = tmp_path / "x.sto"
    p.write_text(STO.format(nrows=5))          # el header promete 5 filas, hay 3
    with pytest.raises(ValueError, match="nRows"):
        read_sto(p)


def test_missing_endheader_raises(tmp_path):
    p = tmp_path / "x.sto"
    p.write_text("a\nb\n")
    with pytest.raises(ValueError, match="endheader"):
        read_sto(p)
