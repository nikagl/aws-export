# S3 Export Script Usage

This guide covers:
- Installing dependencies
- Creating the .env file
- Running s3_export.py and all options

## 1) Install dependencies

```
pip install -r requirements.txt
```

or

```
pip install boto3
```


## 2) Create the .env file

Create aws-export/.env with your AWS credentials:

```
AWS_ACCESS_KEY_ID=YOUR_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY=YOUR_SECRET_ACCESS_KEY
```

## 3) Run the script

List objects only:

```
python .\s3_export.py --bucket achmea-s3-bucket --prefix export/ --list-only
```

Download all objects under a prefix:

```
python .\s3_export.py --bucket achmea-s3-bucket --prefix export/ --dest downloads
```

Download a specific export folder:

```
python .\s3_export.py --bucket achmea-s3-bucket --prefix export/chatbot/export_08263EC9-0099-4E48-80F5-F95D78BC73C8/ --dest downloads
```

## 4) Script options

```text
--bucket     (required) S3 bucket name
--prefix     S3 prefix to list/download (default: export/)
--dest       Local destination folder (default: downloads)
--region     AWS region (default: eu-west-1)
--profile    AWS profile name (default: AWS_PROFILE env var)
--env-file   Path to .env file (default: aws-export/.env)
--list-only  Only list objects; do not download
--dry-run    Show download actions without downloading
--no-install Do not auto-install missing dependencies
```
