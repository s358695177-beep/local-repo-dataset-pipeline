"""Read repository identity and committed Git blobs."""

import subprocess


def read_blob(process, oid):
    process.stdin.write(oid + b"\n")
    process.stdin.flush()
    header = process.stdout.readline().split()
    if len(header) != 3 or header[:2] != [oid, b"blob"]:
        raise ValueError(f"Unexpected Git blob header for {oid.decode('ascii')}")
    size = int(header[2])
    data = process.stdout.read(size)
    if len(data) != size or process.stdout.read(1) != b"\n":
        raise ValueError(f"Incomplete Git blob {oid.decode('ascii')}")
    return data


def repository_identity(git, root):
    origin = subprocess.run(git + ["config", "--get", "remote.origin.url"],
                            stdout=subprocess.PIPE, check=False)
    return origin.stdout.decode("utf-8").rstrip("\r\n") or root.as_uri()
