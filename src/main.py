from extract import connection_to_email, fetching_last_n_emails
from transform import extract_email_metadata, store_email_attachments, retrieve_pdf_content_from_attachments
from load import upload_and_generate_presigned_urls, load_into_sql

def main():
    mail = connection_to_email()
    messages = fetching_last_n_emails(mail, n=1)

    for idx, msg in enumerate(messages, start=1):
        print(f"Processing an email {idx}...")
        email_data = extract_email_metadata(msg)
        attachments = store_email_attachments(msg)

        pdf_content = retrieve_pdf_content_from_attachments(attachments)

        if attachments:
            print("Uploading to S3 archive folder and generating a secure links...")
            presigned_urls = upload_and_generate_presigned_urls(attachments)
        else:
            presigned_urls = []

        load_into_sql(email_data, presigned_urls, pdf_content)
        print("Email processed and data loaded to SQL.\n")

if __name__ == "__main__":
    main()
