import csv
import os
import tempfile

from src.loader.csv_loader import load_csv


class TestCsvLoader:

    def test_load_basic_csv(self):
        content = "isin,nombre,importe\nIE00B5456744,Vanguard FTSE All-World,10000\nLU0996178371,Amundi S&P500 ESG,8000\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        try:
            records = load_csv(path)
            assert len(records) == 2
            assert records[0]["isin"] == "IE00B5456744"
            assert records[0]["name"] == "Vanguard FTSE All-World"
            assert records[0]["amount"] == "10000"
        finally:
            os.unlink(path)

    def test_load_semicolon_csv(self):
        content = "isin;nombre;importe\nIE00B5456744;Vanguard;10000\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        try:
            records = load_csv(path)
            assert len(records) == 1
        finally:
            os.unlink(path)

    def test_column_aliases(self):
        content = "ISIN,Name,Amount\nIE00B5456744,Vanguard,10000\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        try:
            records = load_csv(path)
            assert len(records) == 1
            assert records[0]["isin"] == "IE00B5456744"
        finally:
            os.unlink(path)

    def test_missing_isin_column(self):
        content = "name,amount\nVanguard,10000\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        try:
            import pytest
            with pytest.raises(ValueError, match="ISIN"):
                load_csv(path)
        finally:
            os.unlink(path)

    def test_empty_csv(self):
        content = "isin,nombre,importe\n"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
            path = f.name
        try:
            records = load_csv(path)
            assert len(records) == 0
        finally:
            os.unlink(path)
