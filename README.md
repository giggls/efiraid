# Ansible role to set up a second EFI-partition for a RAID1 device

## Prerequisites

1. Both RAID1 disks contain an EFI partition created by Debian installer.
2. One of them is used for booting the system and mounted
   (usually to /boot/efi)


## Usage

Adding this repository into a roles directory the following Playbook should
work:

```
- hosts: all
  roles:
    - efiraid
```

You will likely also need to add something like this to your ansible.cfg:

```
[defaults]
library = ./library
facts_modules = ansible_facts_efi2
```
