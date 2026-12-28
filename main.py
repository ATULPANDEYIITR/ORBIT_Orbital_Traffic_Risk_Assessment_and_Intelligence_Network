"""Repository-root launcher; equivalent to running the installed ORBIT module."""

import runpy


if __name__ == "__main__":
    runpy.run_module("orbit", run_name="__main__")
