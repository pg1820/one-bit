"""Exhaustive check of the ONE BIT date predicate (constraint C4).

Claim checked: for a threshold of `a` years and a verification date d,

    age(DOB, d) >= a   <=>   bytes(DOB) <= bytes(T)      (byte-wise, lexicographic)

where DOB and T are ISO 8601 full-date strings "YYYY-MM-DD" and T is the latest
qualifying birth date: T = d with the year reduced by a; when d is 29 February
and the target year is not a leap year, T is 28 February of the target year.

The reference age is the calendar age (completed years), in which a person born
on 29 February completes a year on 1 March in a non-leap year.

The comparison inside the circuit is a 10-byte lexicographic comparison, which
is what numpy does on fixed-width byte strings (dtype 'S10').
"""
import datetime as dt
import numpy as np

DOB_FROM, DOB_TO = dt.date(1900, 1, 1), dt.date(2100, 12, 31)
D_FROM, D_TO = dt.date(2000, 1, 1), dt.date(2100, 12, 31)
THRESHOLDS = (13, 16, 18, 21, 25, 65)


def is_leap(y: int) -> bool:
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def threshold_date(d: dt.date, a: int) -> str:
    y = d.year - a
    if d.month == 2 and d.day == 29 and not is_leap(y):
        return f"{y:04d}-02-28"
    return f"{y:04d}-{d.month:02d}-{d.day:02d}"


def main() -> None:
    n_dob = (DOB_TO - DOB_FROM).days + 1
    dobs = [DOB_FROM + dt.timedelta(days=k) for k in range(n_dob)]
    dob_str = np.array([x.isoformat().encode() for x in dobs], dtype="S10")
    by = np.array([x.year for x in dobs]); bm = np.array([x.month for x in dobs]); bd = np.array([x.day for x in dobs])

    n_d = (D_TO - D_FROM).days + 1
    pairs = 0
    mismatches = 0
    leap_day_cases = 0
    for k in range(n_d):
        d = D_FROM + dt.timedelta(days=k)
        # reference: completed years on date d (negative for people not yet born)
        before_birthday = (d.month < bm) | ((d.month == bm) & (d.day < bd))
        age = d.year - by - before_birthday.astype(int)
        for a in THRESHOLDS:
            T = np.bytes_(threshold_date(d, a).encode())
            circuit = dob_str <= T          # the comparison the circuit performs
            reference = age >= a
            mismatches += int(np.count_nonzero(circuit != reference))
            pairs += n_dob
        if d.month == 2 and d.day >= 28:
            leap_day_cases += 1
    print(f"birth dates checked      : {n_dob:,}  ({DOB_FROM} to {DOB_TO})")
    print(f"verification dates checked: {n_d:,}  ({D_FROM} to {D_TO})")
    print(f"thresholds               : {THRESHOLDS}")
    print(f"(DOB, d, a) triples      : {pairs:,}")
    print(f"dates on 28/29 February  : {leap_day_cases}")
    print(f"mismatches               : {mismatches}")


if __name__ == "__main__":
    main()
