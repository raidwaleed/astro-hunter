import csv
F=open('FINDS.md').read();import re
i=F.find('4803275133590057472');print(F[max(0,i-1800):i+150])
