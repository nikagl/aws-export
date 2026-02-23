import argparse
import os
from pathlib import Path
import subprocess
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="List or download objects from an S3 prefix."
    )
    parser.add_argument("--bucket", required=True, help="S3 bucket name")
    parser.add_argument(
        "--prefix",
        default="export/",
        help="S3 prefix to list/download (default: export/)",
    )
    parser.add_argument(
        "--dest",
        default="downloads",
        help="Local destination folder (default: downloads)",
    )
    parser.add_argument(
        "--region",
        default="eu-west-1",
        help="AWS region (default: eu-west-1)",
    )
    parser.add_argument(
        "--profile",
        default=os.environ.get("AWS_PROFILE"),
        help="AWS profile name (default: AWS_PROFILE env var)",
    )
    parser.add_argument(
        "--env-file",
        default=None,
        help="Path to .env file with AWS credentials (default: script dir .env)",
    )
    parser.add_argument(
        "--no-install",
        action="store_true",
        help="Do not auto-install missing dependencies",
    )
    parser.add_argument(
        "--list-only",
        action="store_true",
        help="Only list objects; do not download",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show download actions without downloading",
    )
    return parser.parse_args()


def load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip("\"").strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def ensure_boto3(allow_install: bool):
    try:
        import boto3
        from botocore.exceptions import ClientError

        return boto3, ClientError
    except ModuleNotFoundError:
        if not allow_install:
            raise
        print("boto3 not found. Installing...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "boto3"],
            check=True,
        )
        import boto3
        from botocore.exceptions import ClientError

        return boto3, ClientError


def make_session(boto3_module, profile: str | None, region: str):
    if profile:
        return boto3_module.Session(profile_name=profile, region_name=region)
    return boto3_module.Session(region_name=region)


def list_objects(client, bucket: str, prefix: str):
    paginator = client.get_paginator("list_objects_v2")
    page_iter = paginator.paginate(Bucket=bucket, Prefix=prefix)
    for page in page_iter:
        for obj in page.get("Contents", []):
            yield obj["Key"], obj["Size"]


def download_object(client, bucket: str, key: str, dest_root: Path, dry_run: bool):
    dest_path = dest_root / key
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    if dry_run:
        print(f"DRY-RUN: {key} -> {dest_path}")
        return
    client.download_file(bucket, key, str(dest_path))
    print(f"Downloaded: {key} -> {dest_path}")


def main() -> int:
    args = parse_args()
    env_file = (
        Path(args.env_file)
        if args.env_file
        else Path(__file__).with_name(".env")
    )
    load_env_file(env_file)
    try:
        boto3, ClientError = ensure_boto3(not args.no_install)
    except (ModuleNotFoundError, subprocess.CalledProcessError) as exc:
        print(
            "Missing dependency boto3. Install with: pip install boto3",
            file=sys.stderr,
        )
        return 1

    session = make_session(boto3, args.profile, args.region)
    s3 = session.client("s3")

    try:
        if args.list_only:
            for key, size in list_objects(s3, args.bucket, args.prefix):
                print(f"{size:>12}  {key}")
            return 0

        dest_root = Path(args.dest).resolve()
        count = 0
        for key, _ in list_objects(s3, args.bucket, args.prefix):
            if key.endswith("/"):
                continue
            download_object(s3, args.bucket, key, dest_root, args.dry_run)
            count += 1
        print(f"Done. Files processed: {count}")
        return 0
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "Unknown")
        message = exc.response.get("Error", {}).get("Message", "")
        print(f"S3 error: {code} - {message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
