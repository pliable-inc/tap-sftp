from tap_sftp.singer_encodings import csv_handler
from tests.configuration.fixtures import get_sample_file_path

def test_sanitize_header():
    """Test the parser."""
    options = {
        'delimiter': ',',
        'key_properties': ['id'],
        'sanitize_header': True,
    }

    with open(get_sample_file_path('unsanitized_file.csv'), 'rb') as file:
        parser = csv_handler.get_row_iterator(file, options=options)



    assert parser.fieldnames == ['id', 'col_2_']


def test_no_sanitized_headers():
    """Test the parser."""
    options = {
        'delimiter': ',',
        'key_properties': ['id'],
        'sanitize_header': False,
    }

    with open(get_sample_file_path('unsanitized_file.csv'), 'rb') as file:

        parser = csv_handler.get_row_iterator(file, options=options)
        
    assert parser.fieldnames == ['id', 'Col($2)']


def test_skip_header():
    """Test the parser."""
    options = {
        'delimiter': ',',
        'key_properties': ['id'],
        'skip_rows': 1,
    }

    with open(get_sample_file_path('skip_rows_file.csv'), 'rb') as file:

        parser = csv_handler.get_row_iterator(file, options=options)

    assert parser.fieldnames == ['id', 'col1']


def test_empty_file_yields_no_rows():
    """A zero-byte CSV is a zero-row stream, not a crash.

    csv.DictReader.fieldnames is None when the stream has no lines at all,
    which used to blow up on `reader.fieldnames + SDC_META_COLUMNS`.
    key_properties is set here because the header check must be skipped too --
    a file with no headers has nothing to validate against.
    """
    options = {
        'delimiter': ',',
        'key_properties': ['id'],
        'sanitize_header': True,
    }

    # Asserted inside the `with`: DictReader does not memoize a None
    # fieldnames, so reading it again after close raises on the shut handle.
    with open(get_sample_file_path('empty_file.csv'), 'rb') as file:
        parser = csv_handler.get_row_iterator(file, options=options)

        assert parser.fieldnames is None
        assert list(parser) == []


def test_archive_with_empty_entry_does_not_break_sibling_streams():
    """One empty file in a zip must not take the other streams down with it.

    Mirrors the production shape: a single archive fanned out to several
    streams by archive_entry_pattern, where one district's extract for an
    unused product arrives empty.
    """
    def read(pattern):
        options = {
            'delimiter': ',',
            'file_name': 'mixed_archive.zip',
            'archive_entry_pattern': pattern,
        }
        with open(get_sample_file_path('mixed_archive.zip'), 'rb') as file:
            readers = csv_handler.get_row_iterators(
                file, options=options, infer_compression=True)
            return [row for reader in readers for row in reader]

    assert read(r'(^|/)SRS\.csv$') == []
    assert read(r'(^|/)AR\.csv$') == [
        {'id': '1', 'col1': 'a'},
        {'id': '2', 'col1': 'b'},
    ]
