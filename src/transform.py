import os
from email.header import decode_header
from email.utils import parseaddr, getaddresses
import fitz  # PyMuPDF for PDF text extraction


def extract_email_metadata(msg):
    """Extracts metadata like subject, sender, receiver, CC, and body from email."""
    subject = msg["subject"]
    from_name, from_addr = parseaddr(msg.get("From"))
    to_name, to_addr = parseaddr(msg.get("To"))

    cc_list = msg.get_all("Cc", [])
    cc_addresses = getaddresses(cc_list)
    cc_names_emails = [(name, addr) for name, addr in cc_addresses]

    body = ""
    for part in msg.walk():
        if part.get_content_type() == "text/plain":
            body += part.get_payload(decode=True).decode(errors='ignore')

    return {
        "subject": subject,
        "from_name": from_name,
        "from_addr": from_addr,
        "to_addr": to_addr,
        "cc": ", ".join([addr for _, addr in cc_names_emails]),
        "body": body
    }


def store_email_attachments(msg, folder="attachments"):
    """Saves email attachments locally."""
    os.makedirs(folder, exist_ok=True)
    files = []
    for part in msg.walk():
        if part.get_content_maintype() == 'multipart' or part.get("Content-Disposition") is None:
            continue
        filename = part.get_filename()
        if filename:
            path = os.path.join(folder, filename)
            with open(path, "wb") as f:
                f.write(part.get_payload(decode=True))
            files.append(path)
    return files


def extract_text_from_pdf(pdf_path):
    """Extracts all text from a PDF file."""
    pdf_text = ""
    try:
        with fitz.open(pdf_path) as pdf:
            for page in pdf:
                pdf_text += page.get_text("text") + "\n"
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
    return pdf_text.strip()


def retrieve_pdf_content_from_attachments(attachments):
    """Finds the first PDF in attachments and extracts its text."""
    for file_path in attachments:
        if file_path.lower().endswith(".pdf"):
            return extract_text_from_pdf(file_path)
    return None
