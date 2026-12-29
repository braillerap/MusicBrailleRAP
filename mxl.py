"""Read the primary MusicXML score from a compressed MXL file."""

from xml.etree import ElementTree
from zipfile import ZipFile


def read_mxl_score(filename):
    """Return the score bytes without extracting archive members to disk."""
    with ZipFile(filename) as archive:
        try:
            manifest = archive.read('META-INF/container.xml')
        except KeyError:
            # Keep support for older archives that only contain score.xml.
            path = 'score.xml'
        else:
            container = ElementTree.fromstring(manifest)
            # MusicXML defines the first rootfile as the primary score.
            rootfile = container.find('{*}rootfiles/{*}rootfile')
            path = rootfile.get('full-path') if rootfile is not None else None
            if not path:
                raise ValueError('Missing primary score path in META-INF/container.xml')

        try:
            return archive.read(path)
        except KeyError as exc:
            raise ValueError(f'Missing score in MXL archive: {path}') from exc
