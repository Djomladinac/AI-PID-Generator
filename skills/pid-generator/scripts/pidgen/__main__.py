"""python -m pidgen build model.json -o out/"""
import sys

from .cli import main

sys.exit(main())
