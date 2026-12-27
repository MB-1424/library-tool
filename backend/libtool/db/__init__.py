"""The database (S-18; CLAUDE_V3.md 4.1, 4.8): one SQLite file in DATA_DIR, opened by one process at a time.

In this order: `InstanceLock(data_dir)` makes this process the only one on the folder; `open_database(lock, settings)`
checks the file, brings it to this version's tables after a backup and gives the one connection that writes. Every
failure is a `DatabaseError` with a stable code (4.12). Nothing outside this package opens SQLite (tested). `restore`
brings a backup back while the program does not run (scripts/restore.py)."""
