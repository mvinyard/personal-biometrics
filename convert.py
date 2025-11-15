import pandas as pd
import re
from datetime import datetime

raw = """
Sunday July 20, 2025: 7:36 AM Mountain Time. Home.
Monday July 21, 2025: 8:05 AM Mountain Time. Home.
Tuesday July 22, 2025: 8:20 AM Mountain Time. Home.
Wednesday July 23, 2025: 8:02 AM Mountain Time. Home.
Wednesday July 23, 2025: 3:40 PM Mountain Time. Home.
Thursday July 24, 2025: 8:10 AM Mountain Time. Home.
Friday July 25, 2025: 10:17 AM Mountain Time. Home.
Saturday July 26, 2025: 7:24 AM Mountain Time. Home. 
Sunday July 27, 2025: 8:50 AM Mountain Time. Home.
Sunday July 27, 2025: 4:14 PM Mountain Time. Home.
Monday July 28, 2025: 7:35 AM Mountain Time. Home.
Tuesday July 29, 2025: 7:25 AM Mountain Time. Home.
Tuesday July 29, 2025: 10:05 AM Mountain Time. Home.
Wednesday July 30, 2025: 7:40 AM Mountain Time. Home.
Thursday July 31, 2025: 7:29 AM Mountain Time. Home.
Friday August 1, 2025: 7:18 AM Mountain Time. Home.
Saturday August 2, 2025: 1:02 PM Mountain Time. Home.
Monday August 4, 2025: 7:53 AM Mountain Time. Home.
Monday August 4, 2025: 10:33 AM Mountain Time. Home.
Tuesday August 5, 2025: 7:26 AM Mountain Time. Home.
Wednesday August 6, 2025: 7:30 AM Mountain Time. Home.
Wednesday August 6, 2025: 10:32 AM Mountain Time. Home.
Thursday August 7, 2025: 8:01 AM Mountain Time. Home.
Friday August 8, 2025: 10:26 AM Mountain Time. Home.
Saturday August 9, 2025: 7:09 AM Mountain Time. Home.
Sunday August 10, 2025: 7:55 AM Mountain Time. Home.
Sunday August 10, 2025: 9:24 AM Mountain Time. Home.
Sunday August 10, 2025: 7:03 PM Mountain Time. Home.
Monday August 11, 2025:  7:29 AM Mountain Time. Home.
Tuesday August 12, 2025:  6:52 AM Mountain Time. Home.
Wednesday August 13, 2025:  7:37 AM Mountain Time. Home.
Wednesday August 13, 2025:  2:02 PM Mountain Time. Home.
Thursday August 14, 2025: 7:39 AM Mountain Time. Home.
Friday August 15, 2025: 6:54 AM Mountain Time. Home.
Friday August 15, 2025: 7:02 PM Mountain Time. Home.
Saturday August 16, 2025: 7:19 AM Mountain Time. Home.
Sunday August 17, 2025: 7:27 AM Mountain Time. Home.
Monday August 18, 2025:  9:47 AM Mountain Time. Home.
Tuesday August 19, 2025:  7:20 AM Mountain Time. Home.
Wednesday August 20, 2025:  7:45 AM Mountain Time. Home.
Friday August 22, 2025: 7:15 AM Mountain Time. Home.
Saturday August 23, 2025: 9:16 PM Mountain Time. Home.
Sunday August 24, 2025: 9:17 AM Mountain Time. Home.
Monday August 25, 2025: 7:52 AM Mountain Time. Home.
Tuesday August 25, 2025: 6:42 AM Mountain Time. Home.
Wednesday August 26, 2025: 7:43 AM Mountain Time. Home.
Wednesday August 27, 2025: 8:03 AM Mountain Time. Home.
Thursday August 28, 2025: 7:53 AM Mountain Time. Home.
Friday August 29, 2025: 8:37 AM Mountain Time. Home.
Sunday August 31, 2025: 9:58 AM Mountain Time. Lakeview Campground (Loop F).
Monday September 1, 2025: 1:20 PM Mountain Time. Home.
Monday September 1, 2025: 8:50 PM Mountain Time. Home.
Tuesday September 2, 2025: 7:37 AM Mountain Time. Home.
Wednesday September 3, 2025: 7:10 AM Mountain Time. Home.
Thursday September 4, 2025: 9:56 AM Mountain Time. Home.
Friday September 5, 2025: 10:35 AM Mountain Time. Home.
Saturday September 6, 2025: 7:15 AM Mountain Time. Home.
Sunday September 7, 2025: 7:02 AM Mountain Time. Home.
Sunday September 7, 2025: 8:30 AM Mountain Time. Home.
Sunday September 7, 2025: 8:36 PM Mountain Time. Home.
Monday September 8, 2025: 7:39 AM Mountain Time. Home.
Tuesday September 9, 2025: 8:53 AM Mountain Time. Home.
Wednesday September 10, 2025: 7:26 AM Mountain Time. Home.
Thursday September 11, 2025: 7:34 AM Mountain Time. Home.
Thursday September 11, 2025: 8:26 PM Mountain Time. Home.
Friday September 12, 2025: 7:20 AM Mountain Time. Home.
Saturday September 13, 2025: 7:09 AM Mountain Time. Home.
Sunday September 14, 2025: 8:09 AM Mountain Time. Home.
Monday September 15, 2025: 7:32 AM Mountain Time. Home.
Tuesday September 16, 2025: 7:18 AM Mountain Time. Home.
Wednesday September 17, 2025: 7:23 AM Mountain Time. Home.
Thursday September 18, 2025: 7:05 AM Mountain Time. Home.
Friday September 19, 2025: 7:32 AM Mountain Time. Home.
Saturday September 20, 2025: 6:42 AM Mountain Time. Home.
Sunday September 21, 2025: 6:59 AM Mountain Time. Home.
Monday September 22, 2025: 7:56 AM Mountain Time. Home.
Monday September 22, 2025: 6:12 PM Mountain Time. Home.
Tuesday September 23, 2025: 8:06 AM Mountain Time. Home.
Wednesday September 24, 2025: 7:13 AM Mountain Time. Home.
Thursday September 25, 2025: 7:05 AM Mountain Time. Home.
Friday September 26, 2025: 6:55 AM Mountain Time. Home.
Saturday September 27, 2025: 8:08 AM Mountain Time. Home.
Sunday September 28, 2025: 5:03 AM Mountain Time. Home.
Monday September 29, 2025: 7:17 AM Mountain Time. Home.
Tuesday September 30, 2025: 2:20 PM Mountain Time. Home.
Tuesday September 30, 2025: 10:00 PM Mountain Time. Home.
Wednesday October 1, 2025: 7:25 AM Mountain Time. Home.
Thursday October 2, 2025: 7:27 AM Mountain Time. Home.
Friday October 3, 2025: 7:06 AM Mountain Time. Home.
Saturday October 4, 2025: 8:59 PM Mountain Time. Home.
Sunday October 5, 2025: 8:05 AM Mountain Time. Home.
Monday October 6, 2025: 7:24 AM Mountain Time. Home.
Monday October 6, 2025: 9:39 AM Mountain Time. Home.
Tuesday October 7, 2025: 7:20 AM Mountain Time. Home.
Wednesday October 8, 2025: 6:34 AM Mountain Time. Home.
Thursday October 9, 2025: 7:13 AM Mountain Time. Home.
Friday October 10, 2025: 10:03 AM Mountain Time. Home.
Friday October 10, 2025: 8:55 PM Mountain Time. Home.
Saturday October 11, 2025: 7:13 AM Mountain Time. Home.
Sunday October 12, 2025: 9:32 AM Mountain Time. Home.
Monday October 13, 2025: 7:47 AM Mountain Time. Home.
Tuesday October 14, 2025: 7:47 AM Mountain Time. Home.
Wednesday October 15, 2025: 9:48 AM Mountain Time. Home.
Thursday October 16, 2025: 7:35 AM Mountain Time. Home.
Friday October 17, 2025: 6:12 AM Mountain Time. Home.
Saturday October 18, 2025: 7:32 AM Mountain Time. Home.
Saturday October 18, 2025: 8:52 AM Mountain Time. Home.
Sunday October 19, 2025: 7:13 AM Mountain Time. Home.
Monday October 20, 2025: 7:45 AM Mountain Time. Home.
Tuesday October 21, 2025: 7:42 AM Mountain Time. Home.
Wednesday October 22, 2025: 10:32 AM Mountain Time. Home.
Thursday October 23, 2025: 7:55 AM Mountain Time. Home.
Friday October 24, 2025: 7:06 AM Mountain Time. Home.
Saturday October 25, 2025: 10:03 AM Mountain Time. Home.
Sunday October 26, 2025: 7:52 AM Mountain Time. Home.
Monday October 27, 2025: 7:52 AM Mountain Time. Home.
Tuesday October 28, 2025: 6:47 AM Mountain Time. Home.
Wednesday October 29, 2025: 7:38 AM Mountain Time. Home.
Thursday October 30, 2025: 7:05 AM Mountain Time. Home.
Friday October 31, 2025: 7:46 AM Mountain Time. Home.
Sunday November 2, 2025: 7:42 AM Mountain Time. Home.
Sunday November 2, 2025: 9:17 AM Mountain Time. Home.
Monday November 3, 2025: 8:20 AM Mountain Time. Home.
Tuesday November 4, 2025: 7:59 AM Mountain Time. Home.
Wednesday November 5, 2025: 8:26 AM Mountain Time. Home.
Thursday November 6, 2025: 7:28 AM Mountain Time. Home.
Friday November 7, 2025: 9:07 PM Mountain Time. Home.
Saturday November 8, 2025: 8:50 AM Mountain Time. Home.
Monday November 10, 2025: 7:36 AM Mountain Time. Home.
Tuesday November 11, 2025: 7:15 AM Mountain Time. Home.
Wednesday November 12, 2025: 9:53 AM Mountain Time. Home.
Thursday November 13, 2025: 7:36 AM Mountain Time. Home.
Friday November 14, 2025: 8:04 AM Mountain Time. Home.
"""

pattern = r"(.*?) (\w+ \d{1,2}, \d{4}): ([\d: ]+(AM|PM)) .*?\. (.*?)\."


def main():
    rows = []

    for line in raw.splitlines():
        m = re.search(pattern, line)
        if m:
            day_name, date_str, time_str, _, location = m.groups()
            dt = datetime.strptime(f"{date_str} {time_str}", "%B %d, %Y %I:%M %p")
            rows.append((dt.isoformat(), location))

    df = pd.DataFrame(rows, columns=["datetime", "location"])

    df.to_csv("data.csv", index=False)

if __name__ == "__main__":
    main()