---
title: "Agent"
source_url: "https://www.gurux.fi/gurux.dlms.ami4/Agent"
scraped_at: "2026-08-18T13:47:17+00:00"
kind: "book"
parent: "../README.md"
---

# Agent

[Original Gurux page](https://www.gurux.fi/gurux.dlms.ami4/Agent)

![Gurux.DLMS.AMI](../assets/0ef224c273-gurux_dlms_ami.png)  
An agent makes the actual [device](../device/README.md) reading and there might be multiple agents if the meters are located in places that are not publicly accessible or the amount of the meters is huge.

Read instructions how to install and configurate [Download and configure the agent](download-and-configure-the-agent.md)

- Name

  Agent name.

- Description

  Agent description.

- Trace level

  If the trace level is Verbose agent connections and disconnections are saved to the agent log.

- Version

  Agent version.

- Threads

  Amount of the threads that read the meters.

- Task wait time

  How often agent asks for new tasks from the Gurux.DLMS.AMI, if the server has not been notified from the new tasks.

- Alive time.

  How often agent reports that it's alive,

- Trace level

  Trace level can be used to save agent information. Trace level is usually not needed, but it's handy when there are problems with the agent. Options are:

  - Off: Agent actions or traces are not saved to the agent log.
  - Info: Agent information actions are saved to agent actions.

Each agent belongs to one or more [agent groups](agent-group.md). Only users who are part of the agent group can access the agent and its settings. This makes using the program safer.

## Child pages

- [Agent group](agent-group.md)
- [Agent log](agent-log.md)
- [Download and configure the agent](download-and-configure-the-agent.md)
