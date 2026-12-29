import unittest
from io import BytesIO
from zipfile import ZipFile

from mxl import read_mxl_score


def make_mxl(files, rootfiles=None):
    data = BytesIO()
    with ZipFile(data, 'w') as archive:
        for path, content in files.items():
            archive.writestr(path, content)
        if rootfiles is not None:
            archive.writestr('META-INF/container.xml',
                             f'<container><rootfiles>{rootfiles}</rootfiles></container>')
    return data


class MxlImportTest(unittest.TestCase):
    def test_score_at_archive_root(self):
        mxl = make_mxl({'score.xml': b'score'}, '<rootfile full-path="score.xml"/>')
        self.assertEqual(read_mxl_score(mxl), b'score')

    def test_nested_score_without_score_xml(self):
        mxl = make_mxl({'music/scale.musicxml': b'scale'},
                       '<rootfile full-path="music/scale.musicxml"/>')
        self.assertEqual(read_mxl_score(mxl), b'scale')

    def test_first_declared_score_wins_over_filename_and_zip_order(self):
        mxl = make_mxl(
            {'score.xml': b'other', 'music/scale.musicxml': b'primary'},
            '<rootfile full-path="music/scale.musicxml"/>'
            '<rootfile full-path="score.xml"/>',
        )
        self.assertEqual(read_mxl_score(mxl), b'primary')

    def test_legacy_archive_without_manifest(self):
        self.assertEqual(read_mxl_score(make_mxl({'score.xml': b'legacy'})), b'legacy')

    def test_missing_declared_score_does_not_load_another_file(self):
        mxl = make_mxl({'score.xml': b'other'}, '<rootfile full-path="missing.xml"/>')
        with self.assertRaisesRegex(ValueError, 'missing.xml'):
            read_mxl_score(mxl)

    def test_missing_primary_path_does_not_use_an_alternative(self):
        mxl = make_mxl({'score.xml': b'other'}, '<rootfile/><rootfile full-path="score.xml"/>')
        with self.assertRaisesRegex(ValueError, 'primary score path'):
            read_mxl_score(mxl)
