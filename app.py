import imaplib
import email 
import yaml

with open("config.yaml") as f:
    content = f.read() 

my_credentials = yaml.load(content, Loader = yaml.FullLoader)

user, password = my_credentials["user"], my_credentials["password"]

imap_url = 'imap.gmail.com'

my_mail = imaplib.IMAP4_SSL(imap_url)

my_mail.login(user, password)

my_mail.select("Inbox")

key = 'FROM'
value = 'dhivakarmlmxiia2@gmail.com'

_, data = my_mail.search(None, key, value)

mail_id_list = data[0].split()

messages = []

for num in mail_id_list:
    typ, data = my_mail.fetch(num, '(RFC822)')  #includes everything from header, body
    messages.append(data)

for msg in messages[-1:]:
    for response_part in msg:
        if type(response_part) is tuple:
            my_message = email.message_from_bytes((response_part[1]))
            print("________________________________________________")
            print("Subject: ", my_message['subject'])
            print("From: ", my_message['from'])
            print("body:")
            for part in my_message.walk():
                print(part.get_content_type())
                if part.get_content_type == 'text/plain':
                    print(part.get_payload(decode=True).decode())

