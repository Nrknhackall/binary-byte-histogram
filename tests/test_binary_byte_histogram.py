import math
import tempfile
import unittest
from pathlib import Path

from binary_byte_histogram import analyze_chunks, analyze_file


class HistogramTests(unittest.TestCase):
    def test_known_byte_counts(self):
        result = analyze_chunks([bytes([0, 0, 255]), bytes([1])])
        self.assertEqual(result["totalBytes"], 4)
        self.assertEqual(result["uniqueByteValues"], 3)
        self.assertEqual(result["counts"][0], 2)
        self.assertEqual(result["counts"][1], 1)
        self.assertEqual(result["counts"][255], 1)

    def test_empty_input_entropy_zero(self):
        result = analyze_chunks([])
        self.assertEqual(result["totalBytes"], 0)
        self.assertEqual(result["entropyBitsPerByte"], 0.0)
        self.assertEqual(len(result["counts"]), 256)

    def test_single_value_entropy_zero(self):
        result = analyze_chunks([b"AAAA"])
        self.assertEqual(result["entropyBitsPerByte"], 0.0)

    def test_uniform_binary_entropy_two_bits(self):
        result = analyze_chunks([bytes([0, 1, 2, 3])])
        self.assertAlmostEqual(result["entropyBitsPerByte"], 2.0)

    def test_all_byte_values_entropy_eight_bits(self):
        result = analyze_chunks([bytes(range(256))])
        self.assertAlmostEqual(result["entropyBitsPerByte"], 8.0)
        self.assertEqual(result["uniqueByteValues"], 256)

    def test_entropy_calculation(self):
        result = analyze_chunks([b"aaab"])
        expected = -(3 / 4 * math.log2(3 / 4) + 1 / 4 * math.log2(1 / 4))
        self.assertAlmostEqual(result["entropyBitsPerByte"], expected)

    def test_file_is_read_in_multiple_chunks(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bytes.bin"
            path.write_bytes(bytes(range(10)))
            result = analyze_file(path, chunk_size=3)
            self.assertEqual(result["totalBytes"], 10)
            self.assertEqual(result["chunkSize"], 3)

    def test_nonpositive_chunk_size_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "positive"):
                analyze_file(Path(folder) / "unused", chunk_size=0)


if __name__ == "__main__":
    unittest.main()
