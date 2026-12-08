# -*- coding: utf-8 -*-
"""CLI interfaces for VoxVault."""

__all__ = ["main"]


def main():
    from src.cli.main import main as _main
    _main()
