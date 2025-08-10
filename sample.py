import boto3

url = boto3.client('s3').generate_presigned_url(ClientMethod = 'get_object', Params = {'Bucket': 'dhivakar-email-attachments', 
'Key': 'challenge-event-poster.png'}, ExpiresIn = 60)

print(url)