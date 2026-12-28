"""Repository-root launcher; equivalent to running the installed ORBIT module."""

# ruff: noqa: I001
import runpy


if __name__ == "__main__":
    runpy.run_module("orbit", run_name="__main__")
