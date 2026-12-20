# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///

# The build matrix for postgres-pgbackrest, from postgres.yaml: one image per PostgreSQL
# major, each with its own extensions. build-image.yaml runs this with `uv run matrix.py`,
# in this directory, in place of .github/matrix.py. Tags keep the shared generator's form.

import json
import sys

import yaml

with open("postgres.yaml") as f:
    config = yaml.safe_load(f)

pgbackrest = config["pgbackrest"]["version"]
include = []
for major, entry in config["postgres"].items():
    major = str(major)
    version = entry["version"]
    if version.split(".")[0] != major:
        sys.exit(f"postgres {major}: version {version} is not a {major}.x release")
    extensions = " ".join(entry.get("extensions") or [])
    include.append(
        {
            "build_args": "\n".join(
                [
                    f"POSTGRES_VERSION={version}",
                    f"PGBACKREST_VERSION={pgbackrest}",
                    f"EXTENSIONS={extensions}",
                ]
            ),
            "tag": f"postgres-{version}-pgbackrest-{pgbackrest}",
            "versions": {"postgres": version, "pgbackrest": pgbackrest},
        }
    )

print(json.dumps({"include": include}))
