"""Keep bundled resources separate from portable, writable player data."""
import os
import sys
from pathlib import Path


def data_directory():
    return Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent


def resource_directory():
    return Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent


def configure_runtime():
    if getattr(sys, 'frozen', False):
        os.chdir(resource_directory())
