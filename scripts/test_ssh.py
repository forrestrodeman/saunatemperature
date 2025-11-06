import paramiko
import scp
from pathlib import Path
# Set policy to automatically add hosts to known hosts file
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# Connect to the remote host
client.connect(
	hostname="access-5018861246.webspace-host.com",
	username="a996057",
        allow_agent=False,)
print(client)

LOCALFILE = str(Path("/home/sauna/util/scripts/data/2025-10-27_04:50:39.572859.csv"))
REMOTEPATH = str(Path("/sauna/datapoints/2025-10-27_04:50:39.572859.csv"))

sftp = client.open_sftp()
sftp.put(LOCALFILE,REMOTEPATH,confirm=False)
sftp.close()
sftp.close()
client.close()
