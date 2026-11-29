#!/usr/bin/env python3
"""Sync Fastlane listings and upstream release APKs into the F-Droid repo."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import yaml


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/apps.json"


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def copy_fastlane_metadata(app, checkout):
    source = checkout / app["fastlane_path"]
    if not source.is_dir():
        print(f"No Fastlane metadata for {app['appid']}; leaving existing listing intact.")
        return

    for locale_dir in source.iterdir():
        if not locale_dir.is_dir():
            continue
        target = ROOT / "metadata" / app["appid"] / locale_dir.name
        target.mkdir(parents=True, exist_ok=True)
        for filename, destination in (
            ("title.txt", "title.txt"),
            ("short_description.txt", "summary.txt"),
            ("full_description.txt", "description.txt"),
        ):
            item = locale_dir / filename
            if item.is_file():
                shutil.copy2(item, target / destination)
        images = locale_dir / "images"
        if images.is_dir():
            shutil.copytree(images, target / "images", dirs_exist_ok=True)


def publish_latest_apk(app):
    metadata_path = ROOT / "metadata" / f"{app['appid']}.yml"
    metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
    version = str(metadata.get("CurrentVersion", "")).strip()
    version_code = str(metadata.get("CurrentVersionCode", "")).strip()
    if not version or not version_code:
        raise RuntimeError(f"Missing version information in {metadata_path}")

    tag = app["release_tag"].format(version=version)
    with tempfile.TemporaryDirectory(prefix="fdroid-release-") as temp:
        run(
            "gh", "release", "download", tag,
            "--repo", app["repository"],
            "--pattern", app["apk_pattern"],
            "--dir", temp,
        )
        apk_files = list(Path(temp).glob("*.apk"))
        if len(apk_files) != 1:
            raise RuntimeError(
                f"Expected exactly one APK for {app['appid']} at {tag}; found {len(apk_files)}"
            )
        target = ROOT / "repo" / f"{app['appid']}_{version_code}.apk"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(apk_files[0], target)
        print(f"Staged {target.relative_to(ROOT)} from {app['repository']} release {tag}")


def main():
    apps = json.loads(CONFIG.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="fdroid-upstream-") as temp:
        for index, app in enumerate(apps):
            checkout = Path(temp) / str(index)
            run(
                "git", "clone", "--depth", "1",
                f"https://github.com/{app['repository']}.git", str(checkout),
            )
            copy_fastlane_metadata(app, checkout)
            publish_latest_apk(app)


if __name__ == "__main__":
    main()
