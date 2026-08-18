# Gurux.DLMS.AMI4 documentation mirror

This repository contains an offline Markdown mirror of the Gurux.DLMS.AMI4
documentation. The generated documentation preserves the source site's book
hierarchy, includes documentation pages referenced by the book, and stores
images and downloadable attachments locally.

Start reading at [`docs/gurux-dlms-ami4/README.md`](docs/gurux-dlms-ami4/README.md)
or browse the complete tree in
[`docs/gurux-dlms-ami4/SUMMARY.md`](docs/gurux-dlms-ami4/SUMMARY.md).

## Refresh the mirror

Install the Python dependency and make sure `pandoc` is available, then run:

```shell
python3 scripts/scrape_gurux_ami4.py
```

The scraper checks `robots.txt`, uses a descriptive user agent, spaces out
requests, follows each page's immediate Drupal book children, and validates all
generated local Markdown links.
