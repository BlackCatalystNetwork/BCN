"""Resume check: plain-language feedback on common resume problems (Banks, 2026-11-03).

Rule-based, no AI: the resume text never leaves BCN's server. Each check looks for one thing a
Canadian recruiter or hiring software trips over, most often in CVs written for Nigeria and
elsewhere. Messages are plain sentences that say what we found and what to do. They never promise
interviews, and never suggest inventing anything (Banks, 2026-11-03: checks in plain language).
Checks that come down to a manager's taste (length, "Objective", "Curriculum Vitae", empty words, "I/my",
"References available on request") are worded as common advice ("Many Canadian employers prefer…"),
not rules, because requirements differ by manager (Banks, 2026-11-03).

Word files also tell us where text sits (page header, tables, text boxes, columns), which hiring
software often misreads; PDFs don't, so those checks are Word-only.

`check_resume` returns a list of {'key', 'text'} in order of importance. An empty list means none of
the problems below were found, not that the resume is perfect.
"""
import re

from .normalize import normalize_title

MAX_PAGES = 2
# The check reads this much at most: a 10-page resume is about 30,000 characters. Long, odd text
# (a run of spaces, one huge word) can make the patterns below crawl, so the text is also tidied first.
MAX_CHECK_CHARS = 40_000
MAX_HEADER_CHARS = 2_000
MAX_SKILL_ITEMS = 80
# Word files have no page count until Word lays them out; about 500 words fill a resume page
WORDS_PER_PAGE = 500
FEW_WORDS = 120
# The results check needs enough lines to judge, and flags a resume when under 1 in 6 lines has one
MIN_LINES_FOR_RESULTS = 6
MIN_RESULT_SHARE = 1 / 6
FIRST_PERSON_LIMIT = 6

# Personal details Canadian resumes leave out: (label in the message, pattern). Labels as people
# write them ("Date of birth:", "Marital status"), so a sentence that only mentions a word isn't flagged.
PERSONAL_DETAILS = [
    ('date of birth', r'\b(date of birth|d\.o\.b\.?|dob\s*:|birth\s?date)'),
    ('age', r'^\s*age\s*[:\-]?\s*\d{2}\b'),
    ('marital status', r'\bmarital status\b'),
    ('religion', r'^\s*religion\s*[:\-]'),
    ('gender', r'^\s*(gender|sex)\s*[:\-]'),
    ('nationality', r'^\s*nationality\s*[:\-]'),
    ('state of origin', r'\b(state of origin|local government area|l\.g\.a\b|^\s*lga\s*[:\-])'),
    ('next of kin', r'\bnext of kin\b'),
    ('number of children', r'\b(number of children|no\.? of children|dependants\s*:)'),
]

# ID and immigration document numbers: never on a resume
ID_NUMBERS = [
    ('Social Insurance Number (SIN)', r'\b(social insurance number|s\.i\.n\.?\s*[:#]|\bsin\s*(no\.?|number|#)?\s*[:#]?\s*\d{3}[\s-]?\d{3}[\s-]?\d{3})'),
    ('passport number', r'\bpassport\s*(no\b\.?|number|#)'),
    ('permit or visa number', r'\b(permit|visa)\s*(no\b\.?|number|#)|\buci\s*(no\b\.?|number|#|:)'),
    ('NIN or BVN', r'\b(nin|bvn)\s*(no\b\.?|number|#)?\s*[:#]?\s*\d{6,}'),
]

# Bounded repeats: an unbounded pattern takes minutes on one long run of letters (a slow-request attack)
EMAIL = re.compile(r'[\w.+-]{1,64}@[\w-]{1,63}(\.[\w-]{1,63}){1,8}')
REFERENCES = re.compile(r'references?\s+(are\s+|will\s+be\s+)?(available|provided|furnished)?\s*(up)?on\s+request', re.I)
CV_TITLE = re.compile(r'^\s*curriculum\s+vitae\s*$', re.I | re.M)
OBJECTIVE = re.compile(r'^\s*(career\s+|professional\s+|job\s+)?objectives?\s*:?\s*$', re.I | re.M)
EXPERIENCE_HEADING = re.compile(
    r'^\s*(professional\s+|work\s+|relevant\s+|employment\s+|career\s+|volunteer\s+)?'
    r'(experience|employment(\s+history)?|work\s+history|career\s+history)\b', re.I | re.M)
SKILLS_HEADING = re.compile(
    r'^\s*(key\s+|core\s+|technical\s+|professional\s+)?(skills|competencies|areas\s+of\s+expertise|expertise)\b',
    re.I | re.M)
FIRST_PERSON = re.compile(r'\b(I|my|me|My)\b')
PHONE_NUMBER = re.compile(r'\+?\(?\d[\d\s().-]{8,}\d')

# A line that is only a section heading ("Skills", "WORK EXPERIENCE:"), or a heading followed by a
# colon and the section's first items ("Skills: Excel, SQL")
SECTION_NAMES = {
    'experience': r'(professional |work |relevant |employment |career |volunteer |industry )?'
                  r'(experience|employment( history)?|work history|career history)',
    'skills': r'(key |core |technical |professional |relevant )?(skills( and tools)?|competencies|'
              r'areas of expertise|expertise)',
    'education': r'(education|educational background|academic background|academic qualifications|'
                 r'education and (training|certifications))',
    'other': r'(professional |career )?(summary|profile|objectives?)|certifications?|'
             r'licen[cs]es( and certifications)?|projects|achievements|awards|languages|interests|hobbies|'
             r'references|volunteering|training|courses|publications|personal (details|information)|contact',
}
SECTION_LINE = [(name, re.compile(rf'^\s*({pattern})\s*(:\s*(?P<rest>.*))?$', re.I))
                for name, pattern in SECTION_NAMES.items()]

# Words that claim a quality without showing it (hiring managers skip them)
EMPTY_WORDS = [
    'hardworking', 'hard-working', 'hard working', 'result-oriented', 'results-oriented', 'result oriented',
    'results oriented', 'results-driven', 'result-driven', 'goal-oriented', 'goal oriented',
    'excellent communicator', 'excellent communication skills', 'passionate', 'dynamic', 'team player',
    'go-getter', 'self-motivated', 'highly motivated', 'self-starter', 'self starter',
    'proven track record', 'think outside the box',
]
EMPTY_WORDS_RE = re.compile(r'\b(' + '|'.join(re.escape(w) for w in EMPTY_WORDS) + r')\b', re.I)

# A link to the person's work (Banks, 2026-11-22): a web address, or the name of a profile site.
# Names count on their own because a PDF or Word link often keeps only its words ("LinkedIn",
# "Portfolio") when the text is read, so this stays lenient and never asks for a link that is there.
WORK_LINK = re.compile(
    r'linked\s?in|github|gitlab|behance|dribbble|portfolio|https?://|\bwww\.'
    r'|\b[\w-]+\.(com|ca|io|dev|me|net|org|co|app|page|site)/\S', re.I)
YEAR = re.compile(r'\b(19|20)\d{2}\b')
DATE_NUMBERS = re.compile(r'\b\d{1,2}[/.-]\d{1,2}([/.-]\d{2,4})?\b')
PHONE = re.compile(r'\+?\d[\d\s().-]{7,}\d')
RESULT = re.compile(r'\d+(\.\d+)?\s*%|[$₦£€]\s?\d|\b\d[\d,]*(\.\d+)?\s*(k|m|million|thousand)?\+?\b', re.I)


def _found(pattern, text):
    return re.search(pattern, text, re.I | re.M) is not None


def _join(items):
    if len(items) == 1:
        return items[0]
    return ', '.join(items[:-1]) + ' and ' + items[-1]


def _statement_lines(text):
    """Lines long enough to be a duty or an achievement (6+ words)."""
    return [line for line in text.splitlines() if len(line.split()) >= 6]


def _has_result(line):
    line = PHONE.sub(' ', DATE_NUMBERS.sub(' ', YEAR.sub(' ', line)))
    return RESULT.search(line) is not None


def _sections(text):
    """{'experience': [lines], 'skills': [...], 'education': [...], 'other': [...], 'top': [...]}.
    Lines before the first heading go under 'top'; a section that appears twice is joined."""
    sections = {'top': []}
    current = 'top'
    for line in text.splitlines():
        for name, pattern in SECTION_LINE:
            m = pattern.match(line) if len(line.split()) <= 8 else None
            if m:
                current = name
                sections.setdefault(name, [])
                if m.group('rest'):
                    sections[name].append(m.group('rest'))
                break
        else:
            sections[current].append(line)
    return sections


def _skill_items(lines):
    """Skills listed in a Skills section, split on commas, bullets and pipes."""
    items = []
    for line in lines:
        for part in re.split(r'[,;|•·▪●◦\u2022\uf0b7]|\s-\s', line):
            part = part.strip(' .-*\t')
            if part and len(part) <= 40 and len(part.split()) <= 4:
                items.append(part)
    return items


def _not_shown(skills, rest):
    rest = ' '.join(rest.lower().split())
    return [s for s in skills if not re.search(r'(?<![a-z0-9])' + re.escape(s.lower()) + r'(?![a-z0-9])', rest)]


# Words a duty starts with, never a job title ("Managed compliance with Health Canada rules"
# is a duty, not a title). Title words that look like verbs ("Lead", "Head") are not in this list.
DUTY_VERBS = {
    'managed', 'led', 'ensured', 'coordinated', 'handled', 'supported', 'provided', 'worked',
    'developed', 'implemented', 'reviewed', 'prepared', 'monitored', 'maintained', 'oversaw',
    'supervised', 'conducted', 'performed', 'assisted', 'created', 'built', 'improved', 'reduced',
    'increased', 'trained', 'delivered', 'achieved', 'established', 'introduced', 'responsible',
    'managing', 'leading', 'ensuring', 'coordinating', 'handling', 'supporting', 'providing',
    'developing', 'implementing', 'reviewing', 'preparing', 'monitoring',
}


def _title_notes(experience_lines):
    """Canadian names for job titles in the experience section, from the app's title table.

    Only lines that look like a title line are checked. A title line names the job with its
    employer or dates ("Relationship Officer, First Bank, 2019 to 2025"), or stands alone as a
    few words with no full stop ("Relationship Officer"). A duty bullet is a sentence on its
    own line ("Canada protein claim compliance."), or starts with a duty verb ("Managed
    compliance, audits and reporting"), and is never a title, however short it is.
    """
    notes = []
    for line in experience_lines:
        if not line.strip() or len(line.split()) > 10:
            continue
        parts = re.split(r',|\||–|—|\s-\s|\bat\b|\(|\d', line, maxsplit=1)
        title = parts[0].strip()
        has_remainder = len(parts) > 1 and parts[1].strip() != ''
        if not has_remainder and (len(title.split()) > 4 or line.strip().endswith('.')):
            continue
        if title.split() and title.split()[0].lower() in DUTY_VERBS:
            continue
        found = normalize_title(title) if title else None
        # Only titles Canada usually names differently; "same title" and "used in Canada too" add nothing here
        if (found and 'same title in Canada' not in found['note'] and 'used in Canada too' not in found['note']
                and found['note'] not in notes):
            notes.append(found['note'])
    return notes[:2]


def _has_phone(text):
    """A phone number has 10 or more digits; year ranges like "2019 - 2025" have 8."""
    return any(len(re.sub(r'\D', '', m.group())) >= 10 for m in PHONE_NUMBER.finditer(text))


def _quoted(items):
    return _join([f'"{i}"' for i in items])


def _tidy(text, limit):
    """Text with every run of spaces made one space and every run of blank lines one line break,
    cut to limit characters. Keeps each check quick whatever the file holds."""
    text = re.sub(r'[^\S\n]+', ' ', text[:limit * 4])
    text = re.sub(r' ?\n[\s]*', '\n', text)
    return text[:limit]


def check_resume(text, pages=None, has_picture=False, check_readability=True, layout=None):
    """Plain-language findings for a resume's text, most important first.
    layout comes from read_resume for Word files: header/footer text, tables, text boxes, columns."""
    layout = layout or {}
    text = _tidy(text, MAX_CHECK_CHARS)
    header_text = _tidy(layout.get('header_text', ''), MAX_HEADER_CHARS)
    words = len(text.split())
    findings = []
    sections = _sections(text)

    def add(key, message):
        findings.append({'key': key, 'text': message})

    if check_readability and words == 0:
        add('unreadable', "We couldn't read any text in this file. It may be a scanned picture of "
                          "your resume. Rebuild it in the resume template, save it as .docx or PDF, "
                          "and check it again.")
        return findings

    ids = [label for label, pattern in ID_NUMBERS if _found(pattern, text)]
    if ids:
        add('id_numbers', f'Take out your {_join(ids)}. Never put ID or immigration document '
                          f'numbers on a resume.')

    personal = [label for label, pattern in PERSONAL_DETAILS if _found(pattern, text)]
    if personal:
        add('personal_details', f'Take out your {_join(personal)}. Resumes in Canada leave out '
                                f'personal details like these.')

    if has_picture:
        add('picture', "Your resume has a picture in it. If it's a photo of you, take it out. "
                       "Resumes in Canada don't include one.")

    if check_readability and 0 < words < FEW_WORDS:
        add('few_words', 'We could only read a little of your resume. Hiring software may have the '
                         'same problem. Rebuild it in the resume template and check it again.')

    if EMAIL.search(header_text) or _has_phone(header_text):
        if not EMAIL.search(text) and not _has_phone(text):
            add('header_contact', 'Your contact details are in the page header. Some hiring software skips '
                                  'headers, so move them onto the page, under your name.')
    if layout.get('tables'):
        add('tables', 'Part of your resume is in a table. Hiring software can read tables in the wrong '
                      'order, so use plain lines and headings instead.')
    if layout.get('text_boxes'):
        add('text_boxes', 'Part of your resume is in a text box. Hiring software often skips text boxes, '
                          'so put that text on the page instead.')
    if layout.get('columns'):
        add('columns', 'Your resume is in two columns. Hiring software can mix up the two sides, so use '
                       'one column.')

    if pages and pages > MAX_PAGES:
        add('too_long', f'Your resume is {pages} pages long. Many Canadian employers prefer {MAX_PAGES} pages '
                        f'or fewer. If you shorten it, keep the jobs and details that fit the job you want.')
    elif pages is None and words > WORDS_PER_PAGE * MAX_PAGES:
        add('too_long', f'Your resume looks longer than {MAX_PAGES} pages. Many Canadian employers prefer '
                        f'{MAX_PAGES} pages or fewer. If you shorten it, keep the jobs and details that fit the '
                        f'job you want.')

    if words >= FEW_WORDS and not EMAIL.search(text + '\n' + header_text):
        add('no_email', 'Add your email address at the top, under your name.')

    if words >= FEW_WORDS and not _has_phone(text + '\n' + header_text):
        add('no_phone', 'Add your phone number at the top, next to your email.')

    if words >= FEW_WORDS and not WORK_LINK.search(text + '\n' + header_text):
        add('no_work_link', 'Many hiring managers look at your work before an interview. Add a link to your '
                            'LinkedIn profile at the top, and to a portfolio or GitHub if you have one.')

    if words >= FEW_WORDS and not EXPERIENCE_HEADING.search(text):
        add('no_experience_heading', 'Add a heading called "Work experience" above your jobs, so '
                                     'hiring software can find them. Volunteer work counts too.')

    if words >= FEW_WORDS and not SKILLS_HEADING.search(text):
        add('no_skills_heading', 'Add a "Skills" section that lists your skills and the tools you use.')

    if words >= FEW_WORDS and 'education' not in sections:
        add('no_education_heading', 'Add a heading called "Education" above your degrees and certificates.')

    experience = [line for line in sections.get('experience', []) if line.strip()]
    if len(experience) >= 2 and not YEAR.search('\n'.join(experience)):
        add('no_dates', 'Add the month and year you started and left each job, like "March 2021 to '
                        'June 2024".')

    if CV_TITLE.search(text):
        add('cv_title', 'In Canada it\'s usually called a resume, and many employers expect it to start '
                        'with your name rather than "Curriculum Vitae".')

    if OBJECTIVE.search(text):
        add('objective', 'Many Canadian employers prefer a short summary to an "Objective": 2 or 3 lines '
                         'on the work you do and what you\'re good at.')

    for note in _title_notes(experience):
        add('canadian_title', f'{note} If one of those fits your work, add it in brackets after your '
                              f'title, so hiring software finds you.')

    lines = _statement_lines(text)
    if len(lines) >= MIN_LINES_FOR_RESULTS:
        with_results = sum(1 for line in lines if _has_result(line))
        if with_results / len(lines) < MIN_RESULT_SHARE:
            add('few_results', 'Most of your lines list duties. Where you can, add a result: how '
                               'many, how much, how fast, or what changed. Only use numbers you can '
                               'explain in an interview.')

    skills = _skill_items(sections.get('skills', []))[:MAX_SKILL_ITEMS]
    if skills:
        rest = '\n'.join(line for name, lines_ in sections.items() if name != 'skills' for line in lines_)
        missing = _not_shown(skills, rest)
        if len(missing) >= 3 and len(missing) * 2 >= len(skills):
            add('skills_not_shown', f'Skills like {_quoted(missing[:3])} are in your Skills section but '
                                    f'never come up in your jobs. Where you used them, say so in your jobs.')

    empty = []
    for m in EMPTY_WORDS_RE.finditer(text):
        word = m.group(1).lower()
        if word not in empty:
            empty.append(word)
    if empty:
        add('empty_words', f'Many hiring managers skim past words like {_quoted(empty[:3])}. Showing it '
                           f'with something you did usually says more.')

    if len(FIRST_PERSON.findall(text)) >= FIRST_PERSON_LIMIT:
        add('first_person', 'Many Canadian resumes leave out "I" and "my" and start each line with what '
                            'you did, like "Led", "Built" or "Trained".')

    if REFERENCES.search(text):
        add('references', 'Many employers skip "References available on request", because they ask for '
                          'references when they need them. You could use the space for something else.')

    return findings
