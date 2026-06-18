#!/usr/bin/env python3
"""
Compatibility wrapper.

The old Playwright scraper only saw the initially rendered cards and missed
the paginated MagicBricks API. Use scraper.py for the maintained stdlib
endpoint scraper.
"""

from scraper import main


if __name__ == "__main__":
    main()
