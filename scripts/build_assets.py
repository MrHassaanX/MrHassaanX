#!/usr/bin/env python3
"""Refresh the animated profile terminal with public GitHub statistics.

The terminal template is checked in so the design is reproducible. The
existing hero.svg and divider.svg are independent, unchanged design assets.
Run from any directory: python scripts/build_assets.py
"""
import base64
import json
import os
import struct
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

USER = 'MrHassaanX'
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets'
TEMPLATE = ROOT / 'scripts' / 'terminal-template.svg'
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)


def api(path):
    headers = {'Accept': 'application/vnd.github+json',
               'User-Agent': 'MrHassaanX-profile-assets',
               'X-GitHub-Api-Version': '2022-11-28'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    req = urllib.request.Request('https://api.github.com' + path, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.load(response)


def stats():
    user = api(f'/users/{USER}')
    repos = []
    page = 1
    while True:
        batch = api(f'/users/{USER}/repos?type=owner&per_page=100&page={page}')
        if not isinstance(batch, list):
            raise ValueError('Invalid repository response')
        repos.extend(r for r in batch if not r.get('private', False))
        if len(batch) < 100:
            break
        page += 1
    created = datetime.fromisoformat(user['created_at'].replace('Z', '+00:00'))
    now = datetime.now(timezone.utc)
    years = now.year - created.year
    def anniversary(y):
        try:
            return created.replace(year=created.year + y)
        except ValueError:  # February 29 in a non-leap year
            return created.replace(year=created.year + y, day=28)
    if anniversary(years) > now:
        years -= 1
    days = (now - anniversary(years)).days
    uptime = (f"{years} year{'s' if years != 1 else ''}, " if years else '')
    uptime += f"{days} day{'s' if days != 1 else ''}"
    return {'repos': str(user['public_repos']),
            'stars': str(sum(r['stargazers_count'] for r in repos)),
            'followers': str(user['followers']), 'uptime': uptime}


def png_data(path):
    data = path.read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        raise ValueError(f'Invalid PNG: {path}')
    width, height = struct.unpack('>II', data[16:24])
    if not width or not height:
        raise ValueError(f'Invalid image dimensions: {path}')
    return 'data:image/png;base64,' + base64.b64encode(data).decode('ascii')


def terminal(values):
    root = ET.parse(TEMPLATE).getroot()
    for key in ('repos', 'stars', 'followers', 'uptime'):
        node = root.find(f".//{{{NS}}}text[@id='stat-{key}']")
        if node is None:
            raise ValueError(f'Missing template field: {key}')
        node.text = str(values[key])
        node.set('textLength', str(len(node.text) * 9))
    for key, filename in [('logo-image', 'logo.png'), ('logo-mask-image', 'logo-mask.png')]:
        node = root.find(f".//{{{NS}}}image[@id='{key}']")
        if node is None:
            raise ValueError(f'Missing template image: {key}')
        node.set('href', png_data(OUT / filename))
    ET.indent(root, space='  ')
    result = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    ET.fromstring(result)
    return result


def main():
    # Fetch and validate everything before replacing the current terminal.
    # An API or rendering-input error leaves previously published stats intact.
    result = terminal(stats())
    path = OUT / 'terminal.svg'
    temp = path.with_suffix('.svg.tmp')
    try:
        temp.write_bytes(result)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    print(f'Updated {path.relative_to(ROOT)} ({len(result) // 1024} KiB)')


if __name__ == '__main__':
    main()
