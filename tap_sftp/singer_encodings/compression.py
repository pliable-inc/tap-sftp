import gzip
import re
import zipfile


def infer(iterable, file_name, archive_entry_pattern=None):
    """Uses the incoming file_name and checks the end of the string
    for supported compression types.

    archive_entry_pattern: optional regex. For a .zip holding multiple files,
    only entries whose name matches are yielded — this is how one archive is
    split across several streams (each stream sets its own pattern). When None,
    every entry is yielded (unchanged behaviour)."""
    if not file_name:
        raise Exception("Need file name")

    if file_name.endswith('.tar.gz'):
        raise NotImplementedError("tar.gz not supported")
    elif file_name.endswith('.gz'):
        yield gzip.GzipFile(fileobj=iterable)
    elif file_name.endswith('.zip'):
        matcher = re.compile(archive_entry_pattern) if archive_entry_pattern else None
        with zipfile.ZipFile(iterable) as zip:
            for name in zip.namelist():
                if matcher and not matcher.search(name):
                    continue
                yield zip.open(name)
    else:
        yield iterable
