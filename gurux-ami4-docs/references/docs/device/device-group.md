---
title: "Device group"
source_url: "https://www.gurux.fi/gurux.dlms.ami4/DeviceGroup"
scraped_at: "2026-08-18T13:47:17+00:00"
kind: "book"
parent: "README.md"
---

# Device group

[Original Gurux page](https://www.gurux.fi/gurux.dlms.ami4/DeviceGroup)

![Gurux.DLMS.AMI](../assets/0ef224c273-gurux_dlms_ami.png)  
Each [device](README.md) belongs to one or more device groups. Users who have joined the device group via the [user group](../user/user-group.md) can see the devices and device groups.

A device can be joined into device groups by selecting the "Devices" tab and selecting the devices that are assigned to the device group.

A user group can be joined into device groups by selecting the "User groups" tab and selecting the user groups that you want to associate with the device group.

By selecting an agent group, agents can be selected that read devices belonging to this agent group. This can be used, for example, when the devices are not publicly readable and it is desired that the agents belonging to this device group can be read only by agents assigned to this device group.  
All agents can read the meters that belong to this device group if the device group is not part of any agent groups.
