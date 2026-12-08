---
name: spanish-vacation-balance
description: Work out how many paid holiday days an employee in Spain has left this year - prorated from the start or end date, minus days taken and requested - check the policy against the legal floor, and draft the request for HR without sending it. Use when the user asks how many vacation days they have, can they take a given week off, or about holidays after joining or leaving a company.
---

# Spanish vacation balance

## 1. Policy first

The contract or the collective agreement (convenio) sets the days. Find out:
- days a year and the unit: **calendar** (natural) days or **working** (laborables) days;
- when unused days expire (usually 31 December, or a carry-over date in the agreement);
- whether part of the year is fixed by the company (closures, August).

The law is only the floor: 30 calendar days a year (art. 38 Estatuto de los Trabajadores), about 22 working days.

## 2. Calculate with the script

```bash
python3 scripts/vacation_balance.py --annual 23 --unit working --year 2026 \
    --start 2026-03-01 --taken 5 --pending 2 --as-of 2026-09-30
```

It prorates by days employed in the year (leap years included), subtracts taken and pending days and warns when
the policy is under the legal floor or the balance goes negative. Use `--end` when the contract ends this year.

## 3. Count days correctly

- Subtract only the days actually taken off. In working days, weekends and public holidays in the period do not
  count; check the regional and local holiday calendar.
- **Paid leave is not vacation** (art. 37.3 ET: marriage, moving house, a relative's illness or death, and so
  on). It never comes out of the balance.
- Sick leave during the holiday: those days can be taken later (art. 38.3 ET).

## 4. Scenarios

When the user asks "can I take X off", show the balance after each option (for example the week before or after
a public holiday) so they can pick the one that uses fewer days.

## 5. Draft, do not send

Draft the request for HR or the manager: dates, number of days, balance after the request. The user sends it.

## Does not check

Collective-agreement rules beyond the numbers the user gives, part-time hours, or payment of unused days when
leaving (finiquito); for those, ask HR or a labour adviser.
