"""
BCN Career Skills Matching Engine
Weighted scoring: core skills = 2 pts, supporting = 1 pt
Certification cap at 70% if the member doesn't hold any of the job's certifications.
The cap is final: no title or credential boost lifts a score past it.
"""

import re

from .normalize import normalize_skills, normalize_title

# Stamped on every saved report. Bump it whenever scoring changes, then run
# `manage.py rescore_reports` so members' saved results match what they'd get today.
MATCHER_VERSION = '2026-12-22.1'

# A job whose certifications are all "preferred" (not required) caps at 85%:
# not the hard 70% of a licence like P.Eng, and not uncapped (Banks, 2026-10-21).
# This overrides the job's own max_score_without_cert.
PREFERRED_CERT_CAP = 85


def cert_cap(job):
    certs = job.missing_certifications
    if certs and all('preferred' in c.lower() for c in certs):
        return PREFERRED_CERT_CAP
    return job.max_score_without_cert


def band_for(score):
    return 'strong' if score >= 80 else ('close' if score >= 50 else 'not_shown')


def normalize_skill(skill):
    """Normalize a skill string for comparison."""
    s = skill.lower()
    s = re.sub(r'[/\\()]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    # Common synonyms / aliases
    ALIASES = {
        'crm': 'customer relationship management',
        'hris': 'human resource information system',
        'ats': 'applicant tracking system',
        'sql': 'structured query language',
        'pm': 'project management',
        'ux': 'user experience',
        'ui': 'user interface',
        'cs': 'customer success',
        'qa': 'quality assurance',
        'devops': 'development operations',
        'ml': 'machine learning',
        'ai': 'artificial intelligence',
        'bi': 'business intelligence',
        'pa': 'personal assistant',
        'ea': 'executive assistant',
        # British spelling, common on Nigerian resumes
        'modelling': 'modeling',
    }
    words = s.split()
    expanded = []
    for w in words:
        expanded.append(ALIASES.get(w, w))
    return ' '.join(expanded)


# Words too common to prove a skill on their own: "management" alone must not
# count as "CRM software" or "Classroom management".
GENERIC_WORDS = {
    'management', 'manager', 'managing', 'communication', 'communications', 'analysis',
    'service', 'services', 'software', 'system', 'systems', 'data', 'skills', 'skill',
    'knowledge', 'basics', 'basic', 'advanced', 'tools', 'tool', 'experience', 'support',
    'accuracy', 'proficiency', 'os', 'and', 'the', 'for', 'with', 'of', 'in', 'or', 'to', 'a',
    'an', 'on', 'other', 'similar', 'etc',
}


def _key_words(phrase):
    """Distinctive words of a normalized phrase, with simple plurals folded."""
    out = set()
    for w in phrase.split():
        if len(w) < 2 or w in GENERIC_WORDS:
            continue
        out.add(w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith('ss') else w)
    return out


def _alternatives(required_skill):
    """'Ticketing systems (ServiceNow or Zendesk)' -> the whole phrase, 'Ticketing systems',
    'ServiceNow', 'Zendesk'. 'KYC/KYB' -> 'KYC', 'KYB'. Any one alternative is enough."""
    parts = [required_skill]
    outside = re.sub(r'\([^)]*\)', ' ', required_skill)
    inside = ' or '.join(re.findall(r'\(([^)]*)\)', required_skill))
    for chunk in (outside, inside):
        parts += [p for p in re.split(r'\s+or\s+|/|,', chunk) if p.strip()]
    return [normalize_skill(p) for p in parts]


def _covers(user_words, required_words):
    """All distinctive words for a short skill; at least 2/3 of them for a long one."""
    if not required_words:
        return False
    hit = len(user_words & required_words)
    need = len(required_words) if len(required_words) <= 2 else -(-2 * len(required_words) // 3)
    return hit >= need


def matching_skill(user_skills, required_skill):
    """Return the member's skill that proves required_skill, or None.

    Each of the member's skills is compared on its own (words from two different
    skills are never combined), and generic words never count.
    """
    alts = _alternatives(required_skill)
    for us in user_skills:
        nu = normalize_skill(us)
        uw = _key_words(nu)
        for alt in alts:
            if nu == alt or _covers(uw, _key_words(alt)):
                return us
    return None


def skill_matches(user_skills, required_skill):
    return matching_skill(user_skills, required_skill) is not None


CERT_WORDS = {'certified', 'certification', 'certificate', 'cert', 'designation',
              'license', 'licence', 'licensed', 'chartered'}
CERT_GENERIC = CERT_WORDS | {'preferred', 'level', 'for', 'lawyers', 'the', 'of'}


def _cert_tokens(text, drop_brackets=False):
    """'P.Eng' -> ['PEng'], 'CompTIA A+' -> ['CompTIA', 'A']; keeps original case."""
    text = (text or '').replace('.', '')
    if drop_brackets:
        text = re.sub(r'\([^)]*\)', ' ', text)
    return re.findall(r'[A-Za-z0-9]+', text)


def _is_acronym(token):
    return len(token) >= 2 and token.isupper()


def held_certifications(user_skills, highest_credential, job):
    """Which of the job's certifications the member says they hold.

    A cert counts when its name words (or its acronym, e.g. CAMS, CPHR) appear in
    the member's highest credential, or in a skill that reads like a credential
    ("CAMS certified", "Licensed paralegal"). A bare acronym on its own also counts,
    unless the job lists it as a skill too ("CPA enrollment", "AWS"), since then
    it may only describe the skill.
    """
    entries = [(t, True) for t in [highest_credential] if t]
    entries += [(s, False) for s in user_skills or []]
    entries = [({w.lower() for w in _cert_tokens(t)}, is_cred) for t, is_cred in entries]
    skill_words = {w.lower() for s in list(job.core_skills) + list(job.supporting_skills)
                   for w in _cert_tokens(s)}

    held = []
    for cert in job.missing_certifications:
        for alt in re.split(r'\s+or\s+', cert):
            tokens = [w for w in _cert_tokens(alt, drop_brackets=True) if w.lower() not in CERT_GENERIC]
            acronyms = [w.lower() for w in tokens if _is_acronym(w)]
            key = acronyms or [w.lower() for w in tokens]
            if not key:
                continue
            for words, is_cred in entries:
                if not set(key) <= words:
                    continue
                bare = (len(key) == 1 and acronyms and words == set(key)
                        and key[0] not in skill_words)
                if is_cred or words & CERT_WORDS or bare:
                    held.append(cert)
                    break
            if cert in held:
                break
    return held


def score_match(user_skills, job, highest_credential=None):
    """
    Score a user's skills against a job title.
    Returns a dict with score, matched/missing skills, band, and notes.
    """
    expanded = normalize_skills(user_skills)
    # Which of the member's own skills each match came from (shown on the gap card).
    # A Nigerian-phrasing equivalent is credited to the member's original wording.
    origin = {}
    for us in user_skills:
        for eq in normalize_skills([us]):
            origin.setdefault(eq, us)
    matched_from = {}

    core_matched, core_missing = [], []
    for skill in job.core_skills:
        via = matching_skill(expanded, skill)
        if via:
            core_matched.append(skill)
            matched_from[skill] = origin.get(via, via)
        else:
            core_missing.append(skill)

    supporting_matched, supporting_missing = [], []
    for skill in job.supporting_skills:
        via = matching_skill(expanded, skill)
        if via:
            supporting_matched.append(skill)
            matched_from[skill] = origin.get(via, via)
        else:
            supporting_missing.append(skill)

    # Calculate weighted score
    core_weight = 2
    supporting_weight = 1
    max_core = len(job.core_skills) * core_weight
    max_supporting = len(job.supporting_skills) * supporting_weight
    total_max = max_core + max_supporting

    earned_core = len(core_matched) * core_weight
    earned_supporting = len(supporting_matched) * supporting_weight
    total_earned = earned_core + earned_supporting

    raw_score = (total_earned / total_max * 100) if total_max > 0 else 0

    # Certification cap: applies only when the member holds none of the job's certs
    held = held_certifications(user_skills, highest_credential, job)
    missing_certs = [c for c in job.missing_certifications if c not in held]
    cert_missing = bool(job.missing_certifications) and not held
    cert_capped = False
    if cert_missing and raw_score > cert_cap(job):
        raw_score = cert_cap(job)
        cert_capped = True

    score = round(raw_score)

    band = band_for(score)

    return {
        'job': job,
        'score': score,
        'core_matched': core_matched,
        'core_missing': core_missing,
        'supporting_matched': supporting_matched,
        'supporting_missing': supporting_missing,
        'matched_from': matched_from,
        'cert_missing': cert_missing,
        'cert_capped': cert_capped,
        'certs_held': held,
        'cert_cap': cert_cap(job),
        'missing_certifications': missing_certs,
        'band': band,
        'terminology_note': job.terminology_gap or None,
        'special_warning': job.special_warning or None,
        'total_core': len(job.core_skills),
    }


def _clean_title(text):
    s = re.sub(r'[^a-z0-9 ]', ' ', (text or '').lower())
    return re.sub(r'\s+', ' ', s).strip()


def _title_alternatives(title):
    """'Financial / Accounting Analyst' -> 'financial accounting analyst', 'accounting analyst'.
    'Mobile Developer (iOS / Android)' -> 'mobile developer'. One-word pieces are dropped,
    so "Analyst" alone never names a job."""
    base = re.sub(r'\([^)]*\)', ' ', title)
    parts = [base] + re.split(r'\s*/\s*|\s+or\s+', base)
    # 'Financial / Accounting Analyst': the head noun belongs to both sides
    pieces = re.split(r'\s*/\s*', base)
    if len(pieces) == 2 and ' ' not in pieces[0].strip() and ' ' in pieces[1].strip():
        parts.append(pieces[0] + ' ' + pieces[1].split()[-1])
    out = []
    for p in parts:
        c = _clean_title(p)
        if len(c.split()) >= 2 and c not in out:
            out.append(c)
    return out


def _has_phrase(haystack, phrase):
    return re.search(r'(^| )' + re.escape(phrase) + r'( |$)', haystack) is not None


def get_results_for_user(user_skills, target_sectors, target_title=None, highest_credential=None,
                         current_title=None):
    """Run matching against all jobs, return sorted results.
    Shows jobs from selected sectors at 30%+, plus top matches from other sectors.
    Optionally boosts jobs that match the user's stated target title or credential.
    Jobs that are the Canadian equivalent of the user's current or target title
    (e.g. "Relationship Officer" -> Account Manager) show at 30%+ from any sector
    and get a small boost plus a terminology note.
    """
    from .models import JobTitle

    # Canadian equivalents of the user's own titles: job id -> note
    equivalents = {}
    for t in (current_title, target_title):
        eq = normalize_title(t)
        if eq:
            for job_id in eq['job_ids']:
                equivalents.setdefault(job_id, eq['note'])

    # Jobs the member's own title names outright ("Senior Business Analyst" -> Business
    # Analyst). These show at 30%+ from any sector, like the equivalents above: before,
    # a Business Analyst who picked Technology never saw Business Analyst (a Finance job).
    own_titles = ' '.join(_clean_title(t) for t in (current_title, target_title) if t)
    direct = set()
    if own_titles:
        for job in JobTitle.objects.all():
            if any(_has_phrase(own_titles, alt) for alt in _title_alternatives(job.title)):
                direct.add(job.id)

    target_words = set()
    if target_title:
        for w in re.sub(r'[^a-z0-9 ]', ' ', target_title.lower()).split():
            if len(w) >= 3 and w not in {'and', 'the', 'for', 'with'}:
                target_words.add(w)

    credential_norm = (highest_credential or '').lower()
    cert_boost_jobs = []
    if 'ican' in credential_norm:
        cert_boost_jobs.append('financial_analyst')

    # Primary: selected sectors, 30%+ threshold
    primary_jobs = JobTitle.objects.filter(sector__in=target_sectors)
    results = []
    for job in primary_jobs:
        result = score_match(user_skills, job, highest_credential)
        if result['score'] >= 30:
            result['from_selected_sector'] = True
            results.append(result)

    # Secondary: other sectors, 50%+ threshold (shows transferable skills)
    other_jobs = JobTitle.objects.exclude(sector__in=target_sectors)
    for job in other_jobs:
        result = score_match(user_skills, job, highest_credential)
        threshold = 30 if job.id in equivalents or job.id in direct else 50
        if result['score'] >= threshold:
            result['from_selected_sector'] = False
            results.append(result)

    # Boosts never reduce a score, and scale with evidence: the share of the job's
    # core skills the member has actually shown. No core skill matched, no boost.
    for r in results:
        evidence = len(r['core_matched']) / r['total_core'] if r['total_core'] else 0
        job_words = set()
        for w in re.sub(r'[^a-z0-9 ]', ' ', r['job'].title.lower()).split():
            if len(w) >= 3:
                job_words.add(w)
        target_boost = 0
        if target_words & job_words and r['job'].id not in cert_boost_jobs:
            target_boost = round(15 * evidence)
            if target_boost:
                r['score'] = min(100, r['score'] + target_boost)
                r['target_bump'] = True
        if r['job'].id in cert_boost_jobs:
            r['score'] = min(100, r['score'] + 5)
            r['credential_bump'] = True
        if r['job'].id in equivalents:
            # Doesn't stack past 15 points in total with the target-title boost
            r['score'] = min(100, r['score'] + min(round(10 * evidence), 15 - target_boost))
            r['title_equivalent'] = True
            r['terminology_note'] = equivalents[r['job'].id]
        # The certification cap is final: boosts never lift a score past it
        if r['cert_missing'] and r['score'] > cert_cap(r['job']):
            r['score'] = cert_cap(r['job'])
            r['cert_capped'] = True
        r['band'] = band_for(r['score'])

    # Sort: selected sectors first, then strong > close, then by score
    results.sort(key=lambda r: (
        0 if r.get('from_selected_sector') else 1,
        0 if r['band'] == 'strong' else 1,
        -r['score']
    ))

    return results[:15]
