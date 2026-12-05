#!/usr/bin/env python3
"""Export attribute subsets from V2Fly's published GeoSite data."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen

import yaml


REPO_DIR = Path(__file__).resolve().parent
DEFAULT_RELEASE = (REPO_DIR / "upstream-release.txt").read_text(encoding="ascii").strip()
RELEASE_URL = "https://github.com/v2fly/domain-list-community/releases/download"
SOURCE_NAME = "dlc.dat_plain.yml"
RULE_SETS = (
    ("geolocation-!cn", "@cn"),
    ("geolocation-cn", "@!cn"),
)
RULE_FIELDS = {
    "full": "domain",
    "domain": "domain_suffix",
    "keyword": "domain_keyword",
    "regexp": "domain_regex",
}
ATTRIBUTES = re.compile(r"[\w!-]+(?:,@[\w!-]+)*")


def download_source(release):
    url = f"{RELEASE_URL}/{release}/{SOURCE_NAME}"
    with urlopen(url + ".sha256sum", timeout=30) as response:
        expected_sha256 = response.read().decode("ascii").split()[0]
    with urlopen(url, timeout=30) as response:
        source = response.read()
    if hashlib.sha256(source).hexdigest() != expected_sha256.lower():
        raise ValueError(f"{SOURCE_NAME} failed V2Fly's SHA-256 check")
    return source


def read_lists(source):
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    data = yaml.load(source, Loader=loader)
    lists = {entry["name"]: entry for entry in data["lists"]}
    for name, _ in RULE_SETS:
        entry = lists.get(name)
        if entry is None or len(entry["rules"]) != entry["length"]:
            raise ValueError(f"Missing or incomplete upstream list: {name}")
    return lists


def make_rule_set(lines, attribute):
    matched = {field: [] for field in RULE_FIELDS.values()}
    for line in lines:
        kind, _, body = line.partition(":")
        # V2Fly's datdump appends :@attr1,@attr2 after the rule value.
        value, marker, attrs = body.rpartition(":@")
        if marker and ATTRIBUTES.fullmatch(attrs) and attribute in ("@" + attrs).split(","):
            matched[RULE_FIELDS[kind]].append(value)

    rule = {field: sorted(values) for field, values in matched.items() if values}
    return {"version": 2, "rules": [rule] if rule else []}


def build(lists, compiler, output_dir):
    outputs = []
    with tempfile.TemporaryDirectory(prefix=".build-", dir=output_dir.parent) as temp:
        staging = Path(temp)
        for name, attribute in RULE_SETS:
            tag = f"geosite-{name}{attribute}"
            rule_set = make_rule_set(lists[name]["rules"], attribute)
            json_file = staging / f"{tag}.json"
            srs_file = staging / f"{tag}.srs"
            json_file.write_text(json.dumps(rule_set, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            subprocess.run([compiler, "rule-set", "compile", "--output", srs_file, json_file], check=True)
            count = sum(len(values) for rule in rule_set["rules"] for values in rule.values())
            outputs.append((json_file, srs_file, tag, count))

        output_dir.mkdir(exist_ok=True)
        for json_file, srs_file, tag, count in outputs:
            json_file.replace(output_dir / json_file.name)
            srs_file.replace(output_dir / srs_file.name)
            print(f"{tag}: {count} entries")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", default=DEFAULT_RELEASE, help="V2Fly release tag (default: %(default)s)")
    parser.add_argument("--input", type=Path, help="use a local dlc.dat_plain.yml")
    parser.add_argument("--sing-box", default="sing-box", help="sing-box executable (default: %(default)s)")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{14}", args.release):
        parser.error("--release must be a 14-digit V2Fly release tag")

    source = args.input.read_bytes() if args.input else download_source(args.release)
    build(read_lists(source), args.sing_box, REPO_DIR / "rule-set")


if __name__ == "__main__":
    main()
