from ADC import ADS1115
from zoneinfo import ZoneInfo
import datetime
import time
import pandas as pd
import numpy as np
import paramiko
import scp
from pathlib import Path

##	##	##
debug = False
log_duration_in_seconds = 120.0
##	##	##



# define ADC
adc1 = ADS1115(1, 0x48, 0.001) #bus, address, time to wait after readings (I2c slop?)

# time zone for logging and log start time for name
zone = ZoneInfo("America/Los_Angeles")
log_start = datetime.datetime.now()

# define log dict
datadict = {}
headers = ["Pi Processor Temperature (degC)","Channel A0 Temperature (degC)"]

# record for 1 minute
while (1 > (datetime.datetime.now() - log_start).total_seconds()/log_duration_in_seconds):

	# get log time
	sample_time = datetime.datetime.now().replace(tzinfo=datetime.timezone.utc).astimezone(tz=zone)

	# get measurements
	adc1.getpitemp(False)
	adc1.straight2temp(0,False)

	# iterate into logging dictionary
	datadict[str(sample_time)] = [adc1.pitemp, adc1.A0temperature]

	if debug:
		print(f'{sample_time}     {adc1.pitemp}   {adc1.A0temperature}')
	time.sleep(1)

if debug:
	print(datadict)

# now make it a log
dataframe_log = pd.DataFrame.from_dict(datadict,orient='index',columns=headers)
dataframe_log.index.name = 'datetime'

# and write it to a file as a csv
localfilepath = str(Path(f'/home/sauna/util/scripts/data/{str(log_start)}.csv'))
dataframe_log.to_csv(localfilepath)

### send it to the server
remotefilepath = str(Path(f'/sauna/datapoints/{str(log_start)}.csv'))

# Set policy to automatically add hosts to known hosts file
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# Connect to the remote host
client.connect(
        hostname="access-5018861246.webspace-host.com",
        username="a996057",
        allow_agent=False,)
print(client)

# the actual transfer 
sftp = client.open_sftp()
sftp.put(localfilepath,remotefilepath,confirm=False)
sftp.close()
client.close()
