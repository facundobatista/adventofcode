#!/usr/bin/env python3.15

import os
import sys
from importlib import import_module
from pathlib import Path

lazy import pytest


filepath, mode = sys.argv[1:3]
if not os.path.exists(filepath):
    print(f"File {filepath!r} not found")
    exit(1)

filepath = Path(filepath)
os.chdir(filepath.parent)
sys.path.append(".")
mod = import_module(filepath.stem, package=".")


if mode == "test":
    if len(sys.argv) == 4:
        test_idx = sys.argv[3]
        test_lines_name = f"test_lines_{test_idx}"
        expected_name = f"expected_test_result_{test_idx}"
    else:
        test_lines_name = "test_lines"
        expected_name = "expected_test_result"
    lines = getattr(mod, test_lines_name).strip().split("\n")
    expected = getattr(mod, expected_name)
    extra_data_name = "_extra_data_test"
elif mode == "real":
    lines = [x.strip() for x in open("input", "rt")]
    expected = None
    extra_data_name = "_extra_data_real"
elif mode == "unit":
    pytest.main([filepath] + sys.argv[3:])
    exit(0)
else:
    print("Bad mode")
    exit(1)

# manage extra data
if hasattr(mod, "extra_data"):
    assert mod.extra_data is None
    mod.extra_data = getattr(mod, extra_data_name)

result = mod.run(lines)
if expected is None:
    print("----- Result:")
    print(repr(result))
else:
    if result == expected:
        print("ok :)")
    else:
        print("----- Debería:")
        print(repr(expected))
        print("----- Obtuvimos:")
        print(repr(result))
