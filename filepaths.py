import hashlib
import os


# Hash a file
def hash_file(path: str) -> str:
    h = hashlib.sha256()
    # "rb" Opens the file in binary mode
    with open(path, "rb") as f:
        # Read the file until f.read returns b""
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# It is more efficient than older methods like os.listdir() when you need information such as file type, size or metadata, because it avoids extra system calls
# All the extra information related to the file is already present in entries.
with os.scandir('/Users/satya/work/practice') as entries:
    for entry in entries:
        # entry.name is not the entire path name. It's just the file/directory name. Need to prepend with root directory if we want the whole path name.
        print(f"{entry} {entry.name}, {entry.is_dir()}, {entry.is_file()}")


os.listdir(fs_path)
