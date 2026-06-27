#!/usr/bin/env -S uv run
# /// script
# dependencies = [
#   "requests",
#   "tqdm",
# ]
# ///

import argparse
from pathlib import Path

import requests
from tqdm import tqdm


def download(url: str, output: str | None):
    # Create downloads directory if it doesn't exist
    downloads_dir = Path("downloads")
    downloads_dir.mkdir(exist_ok=True)

    # Determine filename
    if output:
        filename = output
    else:
        filename = Path(url.split("?")[0]).name or "download"

    output_path = downloads_dir / filename

    # Download file
    with requests.get(url, stream=True, timeout=30) as response:
        response.raise_for_status()

        total_size = int(response.headers.get("content-length", 0))

        with open(output_path, "wb") as file, tqdm(
            total=total_size if total_size else None,
            desc=output_path.name,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            ncols=100,
        ) as progress:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)
                    progress.update(len(chunk))

    print(f"\n✔ Download complete!")
    print(f"📁 Saved to: {output_path.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Simple HTTP/HTTPS file downloader")
    parser.add_argument("url", help="URL of the file to download")
    parser.add_argument(
        "-o",
        "--output",
        help="Optional output filename (saved inside the downloads folder)",
    )

    args = parser.parse_args()

    try:
        download(args.url, args.output)
    except requests.HTTPError as e:
        print(f"HTTP Error: {e}")
    except requests.RequestException as e:
        print(f"Network Error: {e}")
    except KeyboardInterrupt:
        print("\nDownload cancelled.")


if __name__ == "__main__":
    main()