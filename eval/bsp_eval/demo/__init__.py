"""v3 demo pipeline: turns a day's plan into Google Calendar requests and an .ics file.

`calendar` holds the pure functions (free time, budget, placement, sync requests);
`ics` writes the iCalendar export. Nothing here imports a Google library or uses the network.
"""
