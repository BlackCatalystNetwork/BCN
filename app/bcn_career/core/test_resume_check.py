"""Resume check (Banks, 2026-11-03): plain-language feedback, and checking never uses up an upload."""
import io

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from . import throttle
from .models import Profile, SkillProfile
from .resume_check import check_resume
from .resume_parser import read_resume
from .test_phase2_data import MediaTestCase, docx_bytes

DOCX = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'

# A resume written the Canadian way: none of the checks should fire on it
GOOD = """Ada Okafor
Calgary, AB | 403-555-0100 | ada.okafor@example.com | linkedin.com/in/ada-okafor
Summary
Compliance analyst with 6 years in transaction monitoring and KYC at a commercial bank.
Skills
Transaction monitoring, KYC, AML investigations, Excel, SQL
Work experience
AML Analyst, Commercial Bank, 2019 to 2025
Reviewed 40 alerts a day and closed 95% within the service target set by the team
Cut the onboarding backlog from 300 files to 50 in three months with a new checklist
Trained 12 new analysts on AML investigations and case notes for audits
Led the quarterly review of 2,000 high-risk accounts with the second line of defence team
Built 3 Excel and SQL reports for regulators and answered follow-up questions within two weeks
Worked with the fraud team on shared alerts and agreed on who owns each case type
Education
Bachelor of Science, Economics, University of Lagos, 2016
""" + ' '.join(['Analyst'] * 40)


def keys(text, **kw):
    return [f['key'] for f in check_resume(text, **kw)]


class CheckRulesTests(SimpleTestCase):
    def test_a_canadian_style_resume_passes(self):
        self.assertEqual(keys(GOOD, pages=2), [])

    def test_personal_details_are_named_in_one_plain_sentence(self):
        text = GOOD + '\nDate of birth: 12/04/1990\nMarital status: Married\nReligion: Christian\nState of origin: Ogun\n'
        found = check_resume(text, pages=2)
        self.assertEqual([f['key'] for f in found], ['personal_details'])
        self.assertEqual(found[0]['text'], 'Take out your date of birth, marital status, religion and state of '
                                           'origin. Resumes in Canada leave out personal details like these.')

    def test_id_numbers_come_first(self):
        text = 'Passport No: A01234567\nNIN: 12345678901\n' + GOOD + '\nGender: Female\n'
        found = keys(text, pages=2)
        self.assertEqual(found[:2], ['id_numbers', 'personal_details'])
        self.assertIn('passport number and NIN or BVN', check_resume(text, pages=2)[0]['text'])

    def test_words_in_a_sentence_are_not_flagged(self):
        # Only labelled details count: these sentences mention the words without listing anything personal
        text = GOOD + ('\nSupported customers of every age and religion with respect and care at the branch\n'
                       'Single point of contact for passport office liaison since 2020 on staff travel\n')
        self.assertEqual(keys(text, pages=2), [])

    def test_photo_length_and_curriculum_vitae(self):
        text = 'Curriculum Vitae\n' + GOOD
        self.assertEqual(keys(text, pages=4, has_picture=True), ['picture', 'too_long', 'cv_title'])
        self.assertIn('4 pages long', check_resume(text, pages=4)[0]['text'])

    def test_word_files_are_judged_by_word_count(self):
        self.assertIn('too_long', keys(GOOD + ' word' * 1100))
        self.assertNotIn('too_long', keys(GOOD))

    def test_missing_email_and_headings(self):
        text = '\n'.join(line for line in GOOD.splitlines()
                         if '@' not in line and line not in ('Skills', 'Work experience', 'Education'))
        self.assertEqual(keys(text, pages=2), ['no_email', 'no_phone', 'no_work_link', 'no_experience_heading',
                                               'no_skills_heading', 'no_education_heading'])

    def test_duties_without_results(self):
        duties = '\n'.join(['Responsible for handling customer accounts and daily reports for the branch'] * 8)
        self.assertEqual(keys(duties, check_readability=False), ['few_results'])

    def test_dates_and_phone_numbers_are_not_results(self):
        lines = '\n'.join([f'Worked at the main branch office from 2015 to 2019, phone +234 803 123 {4567 + i}'
                           for i in range(8)])
        self.assertIn('few_results', keys(lines))

    def test_objective_first_person_and_references(self):
        text = ('Objective\nI want a role where I can use my skills and I can grow my career with me in it\n'
                + GOOD + '\nReferences available upon request\n')
        self.assertEqual(keys(text, pages=2), ['objective', 'first_person', 'references'])

    def test_no_link_to_your_work(self):
        # Banks, 2026-11-22: hiring managers want to see your work before an interview
        bare = GOOD.replace(' | linkedin.com/in/ada-okafor', '')
        self.assertEqual(keys(bare, pages=2), ['no_work_link'])
        self.assertIn('LinkedIn', check_resume(bare, pages=2)[0]['text'])
        # Any of these counts, including link words whose address was lost when the file was read
        for link in ('LinkedIn', 'https://ada.dev', 'www.adaokafor.ca', 'github.com/ada', 'Portfolio',
                     'behance.net/ada', 'ada.dev/work'):
            self.assertEqual(keys(bare.replace('Calgary, AB', f'Calgary, AB | {link}'), pages=2), [], link)
        # A link only in a Word file's page header still counts
        self.assertEqual(keys(bare, pages=2, layout={'header_text': 'linkedin.com/in/ada'}), [])
        # Thin files get the readability message, not this one
        self.assertNotIn('no_work_link', keys('Ada Okafor KYC'))

    def test_unreadable_and_thin_files(self):
        self.assertEqual(keys(''), ['unreadable'])
        self.assertEqual(keys('Ada Okafor KYC'), ['few_words'])
        self.assertEqual(keys('', check_readability=False), [])

    def test_taste_checks_are_advice_not_rules(self):
        # Requirements differ by manager (Banks, 2026-11-03), so these say what many employers prefer
        text = ('Curriculum Vitae\nObjective\n' + '\n'.join(['I did my job and I liked my team and my manager'] * 8)
                + '\nHardworking\nReferences on request\n' + GOOD)
        text = text.replace('linkedin.com/in/ada-okafor', '')
        found = {f['key']: f['text'] for f in check_resume(text, pages=3)}
        for key in ('too_long', 'no_work_link', 'cv_title', 'objective', 'empty_words', 'first_person', 'references'):
            self.assertRegex(found[key], r'\b(Many|usually)\b', key)
            self.assertFalse(found[key].startswith(('Take out', 'Cut', 'Swap', 'Leave out', 'Put')), key)

    def test_messages_are_plain_and_never_promise_results(self):
        everything = ('Curriculum Vitae\nObjective\nPassport number: A1\nDate of birth: 1990\n'
                      + '\n'.join(['I did my job and I liked my team and my manager'] * 8)
                      + '\nReferences on request\n' + ' filler' * 1200)
        findings = check_resume(everything, has_picture=True)
        self.assertGreater(len(findings), 8)
        for f in findings:
            text = f['text'].lower()
            for banned in ('interview guaranteed', 'callback', 'land the job', 'get hired', 'ats-optimized'):
                self.assertNotIn(banned, text)
            self.assertLess(len(f['text']), 260, f['key'])


class NewerChecksTests(SimpleTestCase):
    """Second batch (Banks, 2026-11-03): layout, dates, phone, education, empty words, skills, titles."""

    def test_layout_problems_in_word_files(self):
        found = keys(GOOD, pages=2, layout={'header_text': '', 'tables': True, 'text_boxes': True, 'columns': True})
        self.assertEqual(found, ['tables', 'text_boxes', 'columns'])

    def test_contact_details_only_in_the_header(self):
        body = '\n'.join(line for line in GOOD.splitlines() if '@' not in line)
        found = keys(body, pages=2, layout={'header_text': 'Ada Okafor | 403-555-0100 | ada@example.com | LinkedIn'})
        self.assertEqual(found, ['header_contact'])  # and not "add your email" as well
        self.assertEqual(keys(GOOD, pages=2, layout={'header_text': 'ada@example.com'}), [])

    def test_year_ranges_are_not_phone_numbers(self):
        text = GOOD.replace('403-555-0100 | ', '').replace('2019 to 2025', '2019 - 2025')
        self.assertEqual(keys(text, pages=2), ['no_phone'])
        self.assertEqual(keys(GOOD.replace('403-555-0100', '+234 803 123 4567'), pages=2), [])

    def test_jobs_without_dates(self):
        text = GOOD.replace(', 2019 to 2025', '')
        self.assertEqual(keys(text, pages=2), ['no_dates'])

    def test_empty_words_are_quoted(self):
        text = GOOD.replace('Summary\n', 'Summary\nHardworking team player and a self-starter who is passionate\n')
        found = check_resume(text, pages=2)
        self.assertEqual([f['key'] for f in found], ['empty_words'])
        self.assertIn('"hardworking", "team player" and "self-starter"', found[0]['text'])
        self.assertNotIn('dynamics', keys(GOOD + '\nMicrosoft Dynamics 365', pages=2))

    def test_skills_never_shown_in_jobs(self):
        text = GOOD.replace('Transaction monitoring, KYC, AML investigations, Excel, SQL',
                            'Transaction monitoring, KYC, Power BI, Python, Tableau, Salesforce')
        found = check_resume(text, pages=2)
        self.assertEqual([f['key'] for f in found], ['skills_not_shown'])
        self.assertIn('"Power BI", "Python" and "Tableau"', found[0]['text'])

    def test_one_unshown_skill_is_fine(self):
        self.assertEqual(keys(GOOD.replace('Excel, SQL', 'Excel, SQL, Power BI'), pages=2), [])

    def test_skills_on_the_heading_line(self):
        text = GOOD.replace('Skills\nTransaction', 'Skills: Transaction')
        self.assertEqual(keys(text, pages=2), [])

    def test_canadian_title_from_the_app_title_table(self):
        text = GOOD.replace('AML Analyst, Commercial Bank', 'Relationship Officer, First Bank')
        found = check_resume(text, pages=2)
        self.assertEqual([f['key'] for f in found], ['canadian_title'])
        self.assertTrue(found[0]['text'].startswith('"Relationship Officer" is usually called Account Manager'))
        self.assertIn('add it in brackets after your title', found[0]['text'])

    def test_duty_bullets_are_not_read_as_titles(self):
        # Banks, 2026-12-09: a tester's NHP and protein-claim compliance bullets were read as
        # the finance title "Compliance Officer or AML Analyst"; only the real title on the
        # resume (Quality Assurance Officer) should get a Canadian name
        text = GOOD.replace(
            'AML Analyst, Commercial Bank, 2019 to 2025',
            'Quality Assurance Officer, Food Manufacturer, 2019 to 2025\n'
            'customer technical requirements and Health Canada NHP compliance.\n'
            'Canada protein claim compliance.\n'
            'Led compliance audits across three plants')
        found = check_resume(text, pages=2)
        self.assertEqual([f['key'] for f in found], ['canadian_title'])
        self.assertTrue(found[0]['text'].startswith(
            '"Quality Assurance Officer" is usually called Quality Control Inspector'))
        self.assertNotIn('AML Analyst', ' '.join(f['text'] for f in found))

    def test_regulatory_affairs_title_gets_the_new_canadian_title(self):
        text = GOOD.replace('AML Analyst, Commercial Bank',
                            'Regulatory Affairs Officer, Natural Health Products Ltd')
        found = check_resume(text, pages=2)
        self.assertEqual([f['key'] for f in found], ['canadian_title'])
        self.assertTrue(found[0]['text'].startswith(
            '"Regulatory Affairs Officer" is usually called Regulatory Affairs Associate'))


class ReadResumeTests(SimpleTestCase):
    def test_docx_pictures_are_noticed(self):
        plain = io.BytesIO(docx_bytes(['Ada Okafor']))
        read = read_resume(plain, 'docx')
        self.assertEqual((read.text, read.pages, read.has_picture), ('Ada Okafor', None, False))
        self.assertEqual(read.layout, {'header_text': '', 'tables': False, 'text_boxes': False, 'columns': False})
        self.assertEqual(plain.tell(), 0)

        import zipfile
        buf = io.BytesIO(docx_bytes(['Ada Okafor']))
        with zipfile.ZipFile(buf, 'a') as z:
            z.writestr('word/media/image1.jpeg', b'\xff\xd8')
        self.assertTrue(read_resume(buf, 'docx').has_picture)

    def test_docx_layout_is_read(self):
        import zipfile
        w = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        body = (f'<w:document xmlns:w="{w}"><w:body>'
                '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Skills</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
                '<w:p><w:r><w:txbxContent><w:p><w:r><w:t>Boxed</w:t></w:r></w:p></w:txbxContent></w:r></w:p>'
                '<w:sectPr><w:cols w:num="2"/></w:sectPr></w:body></w:document>')
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as z:
            z.writestr('word/document.xml', body)
            z.writestr('word/header1.xml', f'<w:hdr xmlns:w="{w}"><w:p><w:r><w:t>ada@example.com</w:t></w:r></w:p></w:hdr>')
        layout = read_resume(buf, 'docx').layout
        self.assertEqual(layout, {'header_text': 'ada@example.com', 'tables': True, 'text_boxes': True,
                                  'columns': True})

    def test_broken_pdf_reads_as_nothing(self):
        self.assertEqual(read_resume(io.BytesIO(b'%PDF-1.4 broken'), 'pdf'), ('', None, False, {}))


class SlowFileTests(SimpleTestCase):
    """Security audit (2026-11-07): a tiny crafted file used to tie up the server for over a minute,
    because some patterns slow down badly on long runs of letters or spaces. Each check must stay quick."""

    def assertQuick(self, text, **kw):
        import time
        start = time.monotonic()
        check_resume(text, **kw)
        self.assertLess(time.monotonic() - start, 2)

    def test_long_runs_stay_quick(self):
        filler = ' '.join(['word'] * 130) + '\n'
        for run in ('A' * 200_000, 'a@' + 'b' * 100_000, 'references' + ' ' * 100_000,
                    'sin' + ' ' * 100_000, 'nin' + '\n' * 100_000, 'Skills\n' + 'x, ' * 30_000):
            with self.subTest(run=run[:12]):
                self.assertQuick(filler + run)
                self.assertQuick('Ada', layout={'header_text': run})

    def test_tidying_keeps_the_findings(self):
        spaced = GOOD.replace(' ', '   ').replace('\n', '\n\n  \n')
        self.assertEqual(keys(spaced), keys(GOOD))
        self.assertIn('id_numbers', keys('SIN   :   123  456  789\n' + GOOD))

    def test_many_headers_are_not_all_read(self):
        import zipfile
        w = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('word/document.xml', f'<w:document xmlns:w="{w}"><w:body/></w:document>')
            for i in range(1, 51):
                z.writestr(f'word/header{i}.xml', f'<w:hdr xmlns:w="{w}"><w:p><w:r><w:t>h{i}</w:t></w:r></w:p></w:hdr>')
        self.assertEqual(read_resume(buf, 'docx').layout['header_text'].count('h'), 12)


class CheckPageTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        self.u = User.objects.create_user('c@x.ca', 'c@x.ca', 'longpass123', first_name='Chi')
        Profile.objects.create(user=self.u)
        self.client.force_login(self.u)
        throttle.reset('resume-check', self.u.pk)
        self.addCleanup(throttle.reset, 'resume-check', self.u.pk)

    def check(self, paragraphs, name='cv.docx'):
        return self.client.post('/careers/resume-check/', {'resume': SimpleUploadedFile(name, docx_bytes(paragraphs), DOCX)})

    def test_old_address_redirects(self):
        r = self.client.get('/resume/check/')
        self.assertEqual((r.status_code, r['Location']), (301, '/careers/resume-check/'))

    def test_feedback_shown_and_nothing_kept_or_used_up(self):
        from .views import resume_uploads_left
        before = resume_uploads_left(self.u)
        for _ in range(3):  # re-checks never count (Banks, 2026-11-03)
            r = self.check(GOOD.splitlines() + ['Date of birth: 1990', 'Marital status: Single'])
            self.assertContains(r, 'What to fix')
            self.assertContains(r, 'Take out your date of birth and marital status.')
            self.assertContains(r, 'Check it again')
        self.assertFalse(SkillProfile.objects.exists())
        self.assertEqual(resume_uploads_left(self.u), before)

    def test_clean_resume(self):
        self.assertContains(self.check(GOOD.splitlines()), 'No common problems found')

    def test_wrong_files_refused(self):
        r = self.client.post('/careers/resume-check/', {'resume': SimpleUploadedFile('cv.pdf', b'<html>', 'application/pdf')})
        self.assertContains(r, 'a PDF or Word (.docx) document, so we can')
        r = self.client.post('/careers/resume-check/', {})
        self.assertContains(r, 'Choose a file to check.')

    def test_rate_limited(self):
        from .views import RESUME_CHECKS_PER_HOUR
        for _ in range(RESUME_CHECKS_PER_HOUR):
            self.check(['Ada'])
        self.assertEqual(self.check(['Ada']).status_code, 429)

    def test_linked_from_profile(self):
        self.assertContains(self.client.get('/profile/'), 'href="/careers/resume-check/"')


class UploadShowsCheckTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        from django.core.management import call_command
        call_command('seed_jobs', verbosity=0)
        self.u = User.objects.create_user('d@x.ca', 'd@x.ca', 'longpass123', first_name='Dayo')
        Profile.objects.create(user=self.u)
        self.client.force_login(self.u)

    def upload(self, paragraphs):
        return self.client.post('/resume/', {'mode': 'upload', 'resume': SimpleUploadedFile(
            'cv.docx', docx_bytes(paragraphs), DOCX)}, follow=True)

    def test_skills_step_shows_findings(self):
        r = self.upload(GOOD.splitlines() + ['Date of birth: 1990', 'References available on request'])
        self.assertContains(r, 'Resume check')
        self.assertContains(r, 'Take out your date of birth.')
        self.assertContains(r, 'href="/careers/resume-check/"')

    def test_clean_upload_shows_no_check_section(self):
        self.assertNotContains(self.upload(GOOD.splitlines()), 'Resume check')

    def test_answering_questions_clears_old_findings(self):
        self.upload(GOOD.splitlines() + ['Date of birth: 1990'])
        self.client.post('/resume/', {'mode': 'manual', 'top_skills': 'Excel, KYC'})
        self.assertNotContains(self.client.get('/skills/'), 'Resume check')
