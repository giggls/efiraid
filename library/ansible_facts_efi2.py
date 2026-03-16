#!/usr/bin/python
#
# Gather UUID of second efi partition for Linux software RAID1 setup
#
# based on:
# https://thelinuxcode.com/ansible_custom_facts/
#
# Test with:
# ansible -m ansible_facts_efi2 machine_with_second_efi_partition
#
#

from ansible.module_utils.basic import *
import re
import os

def find_efi2():

  # first find the partition /boot/efi is mounted
  efidev=""
  with open("/proc/mounts", "r") as pmounts:
    for line in pmounts:
      llist=line.split(" ")
      if llist[1]=='/boot/efi':
        efidev=llist[0][5:]
        break
  pmounts.close()
  if (efidev==""):
    return ""
  
  # split efidev into device name and partttion number
  dp = re.search(r'^(.*)([0-9]+)$',efidev)
  efidev=dp.group(1)
  efipart=dp.group(2)

  # check if machine has RAID devices
  if not os.path.isfile("/proc/mdstat"):
    return ""

  # now search RAID1 devices for efidevice
  # and check if corresponding device also contains an efi partition
  found = False
  with open("/proc/mdstat", "r") as pmdstat:
    for line in pmdstat:
      if " raid1 " in line:
        if " "+efidev in line:
          found = True
          break
          
  if not found:
    return ""
  
  # extract device names
  devmatch = re.search(r'^.* raid1 ([^\[]+)([0-9]+)\[[0-1]\] ([^\[]+)([0-9]+)',line)
  devs=devmatch.group(1,3)
  if devs[0]==efidev:
    efi2dev=devs[1]
  else:
    efi2dev=devs[0]
    
  pmdstat.close()

  return "/dev/"+efi2dev+efipart

def dev2uuid(dev):
  for f in os.listdir("/dev/disk/by-uuid"):
    targetdev=os.path.abspath("/dev/disk/by-uuid/"+os.readlink("/dev/disk/by-uuid/"+f))
    if (targetdev == dev):
      return f
  return ""

def main():
  module = AnsibleModule(argument_spec={})

  facts = {
    "efi2_partition": {}
  }
  facts['efi2_partition']['devicename']=find_efi2()
  facts['efi2_partition']['uuid']=dev2uuid(facts['efi2_partition']['devicename'])

  module.exit_json(ansible_facts=facts)

if __name__ == '__main__':
  main()
