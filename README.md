# Wrap Boundary Check

A dependency-free CI assertion for fixed-line-height text rendering. It catches a measurable regression: after crossing a wrapping capacity boundary, a paragraph suddenly measures or paints as a single line.

```csv
expected_lines,measured_px,drawn_lines
64,1408,64
65,1430,65
66,1452,66
```

```sh
python wrap_boundary_check.py samples.csv --boundary 64 --line-height 22
python -m unittest -v
```

Collect `expected_lines` from an independent reference (or deterministic hard breaks), `measured_px` from the layout engine, and `drawn_lines` from the renderer. Use a fixed font, width, and line height with zero padding. Include the boundary and the next two cases; additional unique cases are checked as well. At 22px line height, replacing the 65-line row with `65,22,1` fails. Exit 0 = pass, 1 = mismatch, 2 = incomplete or invalid measurements.

This checks supplied measurements, not screenshots, caret positions, clicks or frame time. Fixtures are synthetic and do not claim to run a native JUI binary.
