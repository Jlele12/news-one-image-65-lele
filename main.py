import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(SRC, "rb") as f:
    data = f.read()
with open(OUT, "wb") as f:
    f.write(data)
os.chmod(OUT, 0o644)
print("wrote", OUT, len(data), "bytes")
