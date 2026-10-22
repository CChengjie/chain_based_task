"""RFC 3339 permits fractional seconds beyond Python 3.9's parser precision."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime/foundation/sys-body'))
from service_cases import _timestamp


class Tests(unittest.TestCase):
    def test_arbitrary_fraction_precision(self):
        for value in ('2026-10-14T08:12:30.123456789Z','2026-10-14T08:12:30.123456789012+08:00','2026-10-14T08:12:30.1Z'):
            self.assertIsNotNone(_timestamp(value))

    def test_explicit_offset_and_valid_date_required(self):
        for value in ('2026-10-14T08:12:30.123456789','2026-02-30T08:12:30Z'):
            with self.assertRaises((AssertionError,ValueError)):_timestamp(value)


if __name__=='__main__':unittest.main()
