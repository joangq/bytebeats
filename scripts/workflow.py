from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import os
import signal
import subprocess
import tempfile

SRC_DIR = Path("src")
OUT_DIR = Path("out")


def render_one(c_file: Path, tmp_dir: Path) -> str:
    name = c_file.stem
    bin_path = tmp_dir / f"bb_{name}"
    wav_path = OUT_DIR / f"{name}.wav"

    subprocess.run(
        ["cc", str(c_file), "-o", str(bin_path), "-lm"],
        check=True,
    )

    bb = subprocess.Popen([str(bin_path)], stdout=subprocess.PIPE)
    try:
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "u8", "-ar", "8000", "-ac", "1",
                "-i", "pipe:0", "-t", "120", str(wav_path),
            ],
            stdin=bb.stdout,
        )
        bb.stdout.close()  # Lets bb receive SIGPIPE as soon as ffmpeg exits
        ff_rc = ff.wait()
        try:
            bb_rc = bb.wait(timeout=5)
        except subprocess.TimeoutExpired:
            bb.kill()
            bb_rc = bb.wait()
    finally:
        bin_path.unlink(missing_ok=True)

    if ff_rc != 0:
        raise RuntimeError(f"ffmpeg failed on {name} (exit {ff_rc})")
    if bb_rc not in (0, -signal.SIGPIPE):
        raise RuntimeError(f"{name} exited unexpectedly (exit {bb_rc})")

    return name


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(SRC_DIR.glob("*.c"))
    if not files:
        print("No .c files found in src/")
        return

    workers = os.cpu_count() or 4
    tmp_root = "/dev/shm" if Path("/dev/shm").is_dir() else None
    print(f"Rendering {len(files)} file(s) across {workers} workers...")

    with tempfile.TemporaryDirectory(dir=tmp_root) as tmp:
        tmp_dir = Path(tmp)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(render_one, f, tmp_dir) for f in files]
            for fut in as_completed(futures):
                print(f"Done: {fut.result()}.wav")


if __name__ == "__main__":
    main()
