---
name: calendar-event-create
description: Add an event to a calendar correctly - right calendar, right time zone and offset, no duplicates, safe to retry - and verify it after creating it. Use when the user asks to add, schedule, book or put something in their calendar, including events found in emails, tickets or messages.
---

# Calendar event create

## Steps

1. **Collect** title, date, start and end (or duration), location, and which calendar. If the end is missing,
   use 1 hour for meetings and the whole day for day events. Do not invent a location.
2. **Time zone.** Write times with an explicit offset, or the IANA zone (`Europe/Madrid`). Mainland Spain and the
   Balearic Islands: `+01:00` in winter, `+02:00` from the last Sunday of March to the last Sunday of October.
   Canary Islands (`Atlantic/Canary`): one hour less, `+00:00` and `+01:00`. Check the event's date, not today's
   offset. Travel events use the local time
   zone of the place.
3. **Pick the calendar by ID.** List calendars first and use the ID; names can repeat. Default to the primary
   calendar only when the user did not say.
4. **Check for duplicates.** Search the same day for an event with a similar title or the same time. If one
   exists, update it or report it; do not add a second one.
5. **Create** with a stable event ID when the API allows it (Google Calendar accepts a lowercase hex `id`, such
   as a hash of title + start), so a retry fails as a duplicate instead of creating a copy.
   Add the source (email subject, booking code) in the description. Do not invite other people unless asked:
   invitations send email.
6. **Verify**: read the event back and check date, time, time zone and calendar. Report one line: what, when,
   where, which calendar.

## Never

Delete or move existing events, or send invitations, without an explicit request.
