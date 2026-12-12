# Career story interview template

Use this for every career-story interview. Each answer becomes the guide on the website and one
entry in BCN's career knowledge base (`core/career_paths.py`). The field each question fills is in
brackets, so whoever writes the entry knows where the answer goes.

Send the questions as they are, add two or three questions about the person's own field, and drop
any that clearly don't apply. Short answers or voice notes are fine.

**Tell the person first:** "We won't use your name or any pay figures. Tell us if you'd rather we
keep employers, schools or programs general."

## Where you started
1. What did you study, and where? What was your last job before Canada? [from_role, from_where]
2. Every job you've had in Canada, in order, with the job title (no employer names needed). [path_in_canada]
3. What is your job title now, and what do you do in a normal week? [to_role]

## Getting in
4. What do employers in Canada call this kind of work? Which job titles should someone search for? [canadian_titles]
5. How long did it take to get your first job in this field, and how did you get it? [time_to_first_job]
6. Which skills got you hired, and which do you use most now? [key_skills]
7. What did hiring managers look for, and what did interviews ask? [employer_expectations]

## Licences, certificates and study
8. Does this work need a Canadian licence or registration? If yes: who is the regulator, which job
   title is protected, and what steps did you go through? [licence]
9. Which certificates did you get? For each one: was it needed, did it help, was it not worth it,
   or is it next for you? Which were free? [certificates]
10. Did you study or take courses in Canada? Did you need to? [training]

## What was hard, and what helped
11. What made the move hard? [barriers]
12. Where are the jobs: which kinds of employers, sectors or job sites? [where_to_look]
13. What would you tell someone making the same move today? [advice]

## Before we publish
14. Can we name any employers, schools or programs you mention, or keep them general?

## After the interview (for BCN, not the interviewee)
- Write the guide, then add the entry to `core/career_paths.py` with only what the person said.
  Leave a field empty rather than guess.
- Check every licence and certificate rule with the regulator or certificate body's own website.
  Put the result, link and date in `checked`. A licence fact goes on a public page only once it is checked.
- Match the roles to the career app's role ids. A role the app doesn't have goes in `missing_from_app`.
- Run `python3 manage.py test core.test_career_paths`.
