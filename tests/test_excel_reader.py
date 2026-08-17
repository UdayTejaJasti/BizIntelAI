from data_engine.ingestion.excel_reader import read_excel_file


def test_excel_reader_function_exists():
    assert callable(read_excel_file)