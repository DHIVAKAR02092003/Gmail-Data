import imaplib
import email
import yaml

def connection_to_email(): 
    with open("config/config.yaml") as f:
        creds = yaml.load(f, Loader=yaml.FullLoader)
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(creds["user"], creds["password"])
    mail.select("inbox")
    return mail

def fetching_last_n_emails(mail, n=11):
    status, messages = mail.search(None, "ALL")
    email_ids = messages[0].split()[-n:]
    return [email.message_from_bytes(mail.fetch(eid, "(RFC822)")[1][0][1]) for eid in email_ids]
