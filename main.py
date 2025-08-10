import imaplib
import email
import yaml
import os
from email.header import decode_header
from email.utils import parseaddr
from email.utils import getaddresses
import pyodbc
import configparser

with open("config.yaml") as f:
    content = f.read()

my_credentials = yaml.load(content, Loader = yaml.FullLoader)
user, password = my_credentials["user"], my_credentials["password"]
imap_url = 'imap.gmail.com'

mail = imaplib.IMAP4_SSL(imap_url)
mail.login(user, password)
mail.select("inbox")

status, messages = mail.search(None, "ALL")
email_ids = messages[0].split()

#status, messages = mail.uid('search', None, 'X-GM-RAW "category:primary"')
#email_ids = messages[0].split()

for eid in email_ids[-1:]:
    status, msg_data = mail.fetch(eid, "(RFC822)")
    msg = email.message_from_bytes(msg_data[0][1])
    print("---------------------------------------------")

    #subject
    print("Subject:", msg["subject"])

    #Sender Details
    from_name, from_addr = parseaddr(msg.get("From"))
    print("Sender Name: ", from_name)
    print("Sender Email: ", from_addr)

    #Receiver Details 
    to_name, to_addr = parseaddr(msg.get("To"))
    print("Receiver name: ", to_name)
    print("Receiver Email: ", to_addr)

    #Cc 
    cc_list = msg.get_all("Cc", [])
    cc_addresses = getaddresses(cc_list)
    for name, addr in cc_addresses:
        print("Cc Name: ", name)
        print("Cc Email: ", addr)

    #Body
    print("Body:")
    for part in msg.walk():
        if part.get_content_type() == "text/plain":
            body_part = part.get_payload(decode=True).decode()
            print(body_part)
   
    #attachments
def save_attachments(msg, download_folder="attachments"):
    os.makedirs(download_folder, exist_ok=True)
    attachment_files = "" 
    for part in msg.walk():
        if part.get_content_maintype() == 'multipart':
            continue
        if part.get('Content-Disposition') is None:
            continue
        # Get the filename
        filename = part.get_filename()
        print(filename)
        if filename:
            filepath = os.path.join(download_folder, filename)
            with open(filepath, 'wb') as f:
                f.write(part.get_payload(decode=True))
                attachment_files += filename + " "
            print(f"Downloaded: {filename}")
    attachment_list = attachment_files.split()
    return attachment_list

enclosures = save_attachments(msg)
save_attachments(msg, download_folder = "attachments")
print(enclosures)

#Loading into SQL Server
config = configparser.ConfigParser()
config.read("../config/config.ini")

server = config['sqlserver']['server']
username = config['sqlserver']['username']
password = config['sqlserver']['password']
database = config['sqlserver']['database']
driver = config['sqlserver']['driver']

conn_str = f"DRIVER={driver};SERVER={server};DATABASE={database};UID={username};PWD={password}"
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

cursor.execute("""
    Insert into email_communications (sender_name, sender_email, receiver_email, cc, subject, body, attachment_1, attachment_2)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (from_name, from_addr, to_addr, addr, msg["subject"], body_part, enclosures[0], enclosures[1]))
conn.commit()

print("Data successfully retrieved and loaded into SQL Server.")

