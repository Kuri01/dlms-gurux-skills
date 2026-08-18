---
title: "Report"
source_url: "https://www.gurux.fi/gurux.dlms.ami4/config/Report"
scraped_at: "2026-08-18T13:47:17+00:00"
kind: "book"
parent: "README.md"
---

# Report

[Original Gurux page](https://www.gurux.fi/gurux.dlms.ami4/config/Report)

The purpose of reports is to allow users to generate reports for the selected devices or device groups. Reports are saved in json format. If attributes are not selected all device attributes are saved for the report.

- Name

  Report name.

- Description

  Report description.

- Report target

  Report target tells report target. It can be e.g. devices or device groups.

- Report delivery

  Report delivery tells how the report is delivered.

- Destination

  Destination tells the email address where the report is sent.

- Range

  Range tells how long the data is collected in the report.

- Count

  The number of reporting values. If the value is zero, all the values in the given range are read. If it is one, only the most recent value is retrieved for the report.

- Interval

  Report generation interval.

- Trace level

  Trace level

Available Report delivery options are:

- Email

  The report is sent by email.

- Caller

  The report is sent to the caller in json format
