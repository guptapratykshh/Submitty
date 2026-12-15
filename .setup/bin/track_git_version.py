#!/usr/bin/env python3

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CURRENT_PATH = os.path.dirname(os.path.realpath(__file__))
CONFIG_DIR = os.path.join(CURRENT_PATH, "..", "..", "config")

if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Record the installed Submitty version")
  parser.add_argument("--config-dir", type=Path, default=Path(CONFIG_DIR))
  args = parser.parse_args()
  submitty_config = args.config_dir / "submitty.json"
  version_path = args.config_dir / "version.json"
  try:
    with open (submitty_config, 'r') as infile:
      config_dict = json.load(infile)
  except:
    print("ERROR: could not locate submitty json")
    sys.exit(1)

  #Grab the directory of the submitty repository from the config/submitty.json
  repository_dir = config_dict['submitty_repository']
  output_dict = {}

  try:
    #run the command 'git rev-parse HEAD' from the submitty repository directory
    current_commit_hash = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository_dir)
    current_commit_hash = current_commit_hash.decode('ascii').strip()
    current_short_commit_hash = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD'], cwd=repository_dir)
    current_short_commit_hash = current_short_commit_hash.decode('ascii').strip()
    print("Commit {0} is currently installed on this system.".format(current_commit_hash))
  except:
    print("ERROR: could not determine commit hash.")
    current_short_commit_hash = 'unknown'
    current_commit_hash = 'unknown'

  try:
    #run the command 'git describe --tag --abbrev=0' from the submitty repository directory
    current_git_tag = subprocess.check_output(['git', 'describe', '--tag', '--abbrev=0'], cwd=repository_dir)
    current_git_tag     = current_git_tag.decode('ascii').strip()
    print("Tag {0} is the most recent git tag.".format(current_git_tag))
  except:
    print("ERROR: could not determine current git tag.")
    current_git_tag = 'unknown'


  #remove newline at the end of the hash and tag and convert them from bytes to ascii.

  output_dict["installed_commit"] = current_commit_hash
  output_dict["short_installed_commit"] = current_short_commit_hash
  output_dict["most_recent_git_tag"] = current_git_tag

  temporary_path = None
  try:
    with tempfile.NamedTemporaryFile("w", dir=args.config_dir, delete=False) as outfile:
      temporary_path = Path(outfile.name)
      json.dump(output_dict, outfile, indent=2)
    temporary_path.chmod(0o644)
    temporary_path.replace(version_path)
  except OSError as exc:
    if temporary_path is not None:
      temporary_path.unlink(missing_ok=True)
    sys.exit(f"ERROR: could not write to {version_path}: {exc}")
