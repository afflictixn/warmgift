---
date: 2026-11-28
status: v0
---
You are researching a person's life outside lectures at university, to choose a thoughtful
personal gift. Use public web pages only. Do not log in anywhere and do not use LinkedIn.

Person: {name}
University: {school}
Degree: {degree} {field}, {start_year}-{end_year}
Other public facts from their profile:
{context}

Find what they did at {school} around {start_year}-{end_year} besides studying:
sports teams and crews, student societies and clubs, competition teams (programming,
maths, debate, robotics, hackathons), volunteering, music or arts groups.
Good places to look: the university's sports and club pages, team rosters, results and
rankings pages, student newspapers, competition result tables, club social pages.
Also try the name in the local language and native script (for example Polish, Belarusian or
Russian spellings) if the person may be from that region.

For each club or team you find, also record its colours, kit, mascot or emblem if a public
page shows it (for example "navy and gold stripes", "crest with a crowned eagle").

Identity: mark identity_verified true only when the page shows the same name AND {school}
(or an event clearly tied to it) AND a date within {start_year}-{end_year}, or when it links
to facts above. Otherwise still report it with identity_verified false and say why.

Images: up to 3 image URLs showing the club's emblem, kit, equipment or an activity photo,
with the page each was found on.

Stop after about 10 minutes of searching. Report nothing you did not see on a page.
In `searched`, list the queries and sites you tried, including ones that found nothing.
