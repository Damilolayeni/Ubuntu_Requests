#!/usr/bin/env python3

import os
import sys
import time
from urllib.parse import urlparse

try:
    import requests
except ImportError:
    print("The 'requests' library is required but not installed.\nInstall it with: python -m pip install requests")
    sys.exit(1)


def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def extract_filename_from_url(url: str) -> str:
    parsed = urlparse(url)
    name = os.path.basename(parsed.path)
    return name


def ext_from_content_type(content_type: str) -> str:
    if not content_type:
        return ""
    ct = content_type.split(";")[0].strip().lower()
    mapping = {
        'image/jpeg': '.jpg',
        'image/jpg': '.jpg',
        'image/png': '.png',
        'image/gif': '.gif',
        'image/webp': '.webp',
        'image/bmp': '.bmp',
        'image/svg+xml': '.svg'
    }
    return mapping.get(ct, '')


def unique_filepath(directory: str, filename: str) -> str:
    base, ext = os.path.splitext(filename)
    if not base:
        base = str(int(time.time()))
    candidate = os.path.join(directory, base + ext)
    counter = 1
    while os.path.exists(candidate):
        candidate = os.path.join(directory, f"{base}_{counter}{ext}")
        counter += 1
    return candidate


def save_stream_to_file(response, path: str, chunk_size: int = 8192) -> None:
    with open(path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                f.write(chunk)


def download_image(url: str, target_dir: str) -> str:
    ensure_dir(target_dir)

    try:
        resp = requests.get(url, stream=True, timeout=15)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to fetch URL: {e}") from e

    filename = extract_filename_from_url(url)

    if not filename or filename.strip() == '':
        ext = ext_from_content_type(resp.headers.get('Content-Type', ''))
        if not ext:
            ext = '.img'
        filename = f"image_{int(time.time())}{ext}"

    base, ext = os.path.splitext(filename)
    if not ext:
        ct_ext = ext_from_content_type(resp.headers.get('Content-Type', ''))
        if ct_ext:
            filename = base + ct_ext

    filepath = unique_filepath(target_dir, filename)

    try:
        save_stream_to_file(resp, filepath)
    except OSError as e:
        raise RuntimeError(f"Failed to save image to disk: {e}") from e

    return filepath


def main():
    print("Image fetcher — will save images under the 'Fetched_Images' directory.")
    url = input('Enter the image URL: ').strip()
    if not url:
        print('No URL provided — exiting.')
        return

    target_dir = os.path.join(os.getcwd(), 'Fetched_Images')

    try:
        saved = download_image(url, target_dir)
    except RuntimeError as e:
        print(f"Error: {e}")
        return

    print(f"Image saved to: {saved}")


if __name__ == '__main__':
    main()
