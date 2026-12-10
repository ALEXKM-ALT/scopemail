"""Failures of a connected mail account, with a machine-readable code."""

from __future__ import annotations


class ClientMailError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
