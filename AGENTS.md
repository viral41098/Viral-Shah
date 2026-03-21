# AGENTS.md

## Cursor Cloud specific instructions

### Repository overview

This is a bare/empty repository with a C/C++ `.gitignore` but **no source code, build system, or dependency files** as of the current state. Other branches contain only Markdown documentation (options trading guides).

### Toolchain

The VM has `gcc 13`, `g++ 13`, `make 4.3`, `cmake 3.28` pre-installed — no additional setup is needed for C/C++ development.

### Development notes

- There are no lint tools, test frameworks, build scripts, or runnable services configured.
- No `package.json`, `requirements.txt`, `Makefile`, `CMakeLists.txt`, or any other dependency/build manifest exists.
- If source code is added in the future, update this file and the VM update script accordingly.
