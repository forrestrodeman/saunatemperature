import smbus
import subprocess
import time
import datetime
import math
from zoneinfo import ZoneInfo

class ADS1115:
	def swap2bytes(self,bytewords):
		return (bytewords>>8 |bytewords<<8)&0xFFFF


	def __init__(self, DevBus, DevAddr,buffer_s):

		## Addresses
		self.DevBus = DevBus
		self.DevAddr = DevAddr
		## Registers
		self.ConversionReg = 0x00
		self.ConfigReg = 0x01

		# words
		self.ReadA0Single = 0b1100000110000011
		self.ReadA1Single = 0b1101010110000011

		self.Bus = smbus.SMBus(DevBus)
		self.Config_0 = self.swap2bytes(self.Bus.read_word_data(self.DevAddr, self.ConfigReg)) 
		print(f'{bin(self.Config_0)} - Initial Config at {hex(self.DevAddr)}')

		#timing
		self.buffer_s = buffer_s
		time.sleep(self.buffer_s)

		# resistors

		self.A0resistor = 9790 # ohms

		# thermistor coefficients
		self.a = 1.12924*10**-3
		self.b = 2.341077*10**-4
		self.c = 8.775468*10**-8

	def getbinary(self,channel,debug):

		config_binary = getattr(self,f'ReadA{channel}Single')

		self.Bus.write_word_data(self.DevAddr, self.ConfigReg, self.swap2bytes(config_binary))
		time.sleep(self.buffer_s)
		setattr(self,f'A{channel}binary', self.swap2bytes(self.Bus.read_word_data(self.DevAddr,self.ConversionReg)))
		time.sleep(self.buffer_s)
		if debug:
			print(bin(getattr(self,f'A{channel}binary')))


	def getvoltage(self,channel,debug):
		setattr(self, f'A{channel}voltage',self.A0binary*0.0001875)
		if debug:
                        print(str(getattr(self,f'A{channel}voltage'))+'V')

	def getresistance(self,channel,debug):
		setattr(self, f'A{channel}resistance' ,(getattr(self,f'A{channel}voltage'))/((4.975 - (getattr(self,f'A{channel}voltage')))/9760))
		if debug:
                        print(str(getattr(self,f'A{channel}resistance'))+'ohm')

	def gettemperature(self,channel,debug):
		setattr(self,f'A{0}temperature',round(((1/(self.a+self.b*math.log(getattr(self,f'A{channel}resistance'))+self.c*(math.log(getattr(self,f'A{channel}resistance')))**3))-273.15),1))
		if debug:
			print(str(getattr(self,f'A{channel}temperature')))

	def straight2temp(self,channel,debug):
		self.getbinary(channel,debug)
		self.getvoltage(channel,debug)
		self.getresistance(channel,debug)
		self.gettemperature(channel,debug)


	def getpitemp(self,debug):
		self.pitemp = float(str(subprocess.check_output(["vcgencmd","measure_temp"]))[7:11])
		if debug:
			print(self.pitemp)
if __name__ == "__main__":

	# inst class
	adc1 = ADS1115(1,0x48,0.02)

	# time zone for logging and log start time for name
	zone = ZoneInfo("America/Los_Angeles")
	log_start = datetime.datetime.now()

	
	# record for 1 minute
	while (1 > (datetime.datetime.now() - log_start).total_seconds()/60.0):
		adc1.getpitemp(False)
		adc1.straight2temp(0,False)
		print(f'{datetime.datetime.now().replace(tzinfo=datetime.timezone.utc).astimezone(tz=zone)}	{adc1.pitemp}	{adc1.A0temperature}')
		time.sleep(1)
