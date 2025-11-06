import subprocess
from datetime import datetime
from time import sleep
import pandas as pd
import numpy as np
from pathlib import Path
import paramiko
from scp import SCPClient

# controls
debug__mode = 1
keep_this_train_rolling = 1
write_logs = 1
interval = 1
duration = 5

def trigger_list(interval_second):
	triggers = np.arange(0,60,interval_second)
	return triggers

def is_trigger(seconds_when_to_trigger):
	return any(datetime.now().second == t for t in seconds_when_to_trigger)

if __name__ == "__main__":
	# log start time
	log_start_time = str(datetime.now()).replace(" ","_")
	# set up interval for logging
	triggers = trigger_list(interval)

	# initialize dict for logging
	datadict = {}

	for x in range(duration):
		sleep(1)
		if is_trigger(triggers):
			dk = datetime.now()
			debug_values = dk.microsecond/10000
			k = subprocess.check_output(["vcgencmd","measure_temp"])
			processor_temp = float(str(k)[7:11])

			# print some debugging stuff
			if debug__mode:
				print(dk)

			# iterate info into a dictionary
			datadict[str(dk)] = [debug_values, processor_temp]
			if debug__mode:
				print(datadict)

	# now turn it into a dataframe and set the index
	dataframe_log = pd.DataFrame.from_dict(datadict,orient='index',columns=['debug_temperature','processor_temp'])
	dataframe_log.index.name = 'datetime'

	filepath = Path(f"~/util/scripts/data/{log_start_time}.csv")
	if debug__mode:
		print(filepath)

	dataframe_log.to_csv(filepath)

	sleep(10)
	if debug__mode:
		print(dataframe_log.head())


	scp = SCPClient(ssh.get_transport())
	scp.transfer("filepath","~/sauna/datapoints/")
	
	# Set policy to automatically add hosts to known hosts file
	client = paramiko.SSHClient()
	client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
	
	# Connect to the remote host
	client.connect(
    		hostname="access-5018861246.webspace-host.com",
    		username="a996057",
    		allow_agent=False,)

	print(client)
