# Binary Byte Histogram

Stream a binary file and count occurrences of all 256 byte values. The JSON report includes total size, number of distinct byte values, per-byte counts, and Shannon entropy in bits per byte. Entropy summarizes the distribution; it is not a security or randomness test.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py binary_byte_histogram.py archive.bin
py binary_byte_histogram.py sample.dat --chunk-size 4096
```

The program uses a bounded read buffer and does not load the entire file into memory. Empty files report zero entropy. Invalid chunk sizes and unreadable files return exit code `2`.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
