import pyodbc
import configparser
import boto3
import os

def upload_and_generate_presigned_urls(filepaths):
    config = configparser.ConfigParser()
    config.read("config/config.ini")

    s3 = boto3.client("s3",aws_access_key_id=config["s3"]["aws_access_key_id"],
                           aws_secret_access_key=config["s3"]["aws_secret_access_key"],
                           region_name=config["s3"]["region"]
    )
    bucket = config["s3"]["bucket_name"]

    presigned_links = []

    for local_path in filepaths:
        filename = os.path.basename(local_path)
        s3_key = f"archive/{filename}"

        # Uploading a file to S3 archive/ folder
        s3.upload_file(local_path, bucket, s3_key)

        url = s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": bucket, "Key": s3_key},
            ExpiresIn=604800  # For next 7 days(private urls)
        )
        presigned_links.append(url)

    return presigned_links

def load_into_sql(data, s3_links, pdf_content):
    config = configparser.ConfigParser()
    config.read("config/config.ini")
    conn_str = (
        f"DRIVER={config['sqlserver']['driver']};"
        f"SERVER={config['sqlserver']['server']};"
        f"DATABASE={config['sqlserver']['database']};"
        f"UID={config['sqlserver']['username']};"
        f"PWD={config['sqlserver']['password']}"
    )
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO email_communications
        (sender_name, sender_email, receiver_email, cc, subject, body, attachment_1, attachment_2, pdf_content)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["from_name"], data["from_addr"], data["to_addr"], data["cc"], data["subject"], data["body"],
        s3_links[0] if len(s3_links) > 0 else None,
        s3_links[1] if len(s3_links) > 1 else None,
        pdf_content
    ))

    conn.commit()
    conn.close()
