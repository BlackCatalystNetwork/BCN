import io
import os
import shutil
import tempfile
import zipfile
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from talent.models import EmployerRole, Introduction, TalentProfile
from .accounts import purge_old_resumes
from .models import (GapReport, KitFailure, MemberConnection, Profile, ShareToken, SkillProfile,
                     Transaction)
from .resume_parser import extract_text_from_docx, sniff_type


def docx_bytes(paragraphs):
    w = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    body = ''.join(f'<w:p><w:r><w:t>{p}</w:t></w:r></w:p>' for p in paragraphs)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('[Content_Types].xml', '<Types/>')
        z.writestr('word/document.xml', f'<w:document xmlns:w="{w}"><w:body>{body}</w:body></w:document>')
    return buf.getvalue()


class MediaTestCase(TestCase):
    def setUp(self):
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media)
        o = override_settings(MEDIA_ROOT=self.media)
        o.enable()
        self.addCleanup(o.disable)


class DeleteAccountTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        self.u = User.objects.create_user('a@x.ca', 'a@x.ca', 'longpass123', first_name='Ada')
        Profile.objects.create(user=self.u)
        sp = SkillProfile.objects.create(user=self.u, source='resume_upload', extracted_skills=['Excel'])
        sp.resume_file.save('r.pdf', ContentFile(b'%PDF-1.4'))
        self.path = sp.resume_file.path
        gr = GapReport.objects.create(user=self.u, skill_profile=sp, results=[])
        self.st = ShareToken.objects.create(user=self.u, gap_report=gr, token='bcn-' + 'z' * 22)
        other = User.objects.create_user('b@x.ca', 'b@x.ca', 'longpass123')
        MemberConnection.objects.create(requester=other, target=self.u)
        KitFailure.objects.create(email='a@x.ca', event_type='signup')
        self.tx = Transaction.objects.create(user=self.u, status='completed')
        tp = TalentProfile(user=self.u, province='AB', work_authorized=True)
        tp.opt_in(); tp.save()
        self.client.force_login(self.u)

    def test_wrong_password_deletes_nothing(self):
        r = self.client.post('/profile/delete/', {'password': 'nope', 'confirm_delete': '1'})
        self.assertContains(r, 'nothing was deleted')
        self.assertTrue(User.objects.filter(pk=self.u.pk).exists())
        self.assertTrue(os.path.exists(self.path))

    def test_unticked_confirmation_deletes_nothing(self):
        r = self.client.post('/profile/delete/', {'password': 'longpass123'})
        self.assertContains(r, 'Tick the box to confirm')
        self.assertTrue(User.objects.filter(pk=self.u.pk).exists())

    def test_no_browser_popup_needed(self):
        html = self.client.get('/profile/').content.decode()
        self.assertIn('name="confirm_delete"', html)
        self.assertNotIn('confirm(', html)

    def test_delete_removes_everything_and_unlinks_payments(self):
        r = self.client.post('/profile/delete/', {'password': 'longpass123', 'confirm_delete': '1'})
        self.assertContains(r, 'Your account and data are deleted')
        self.assertFalse(User.objects.filter(email='a@x.ca').exists())
        self.assertFalse(os.path.exists(self.path))
        for model in (Profile, SkillProfile, GapReport, ShareToken, TalentProfile, MemberConnection, KitFailure):
            self.assertFalse(model.objects.exists(), model.__name__)
        self.tx.refresh_from_db()
        self.assertIsNone(self.tx.user)
        self.assertEqual(self.client.get(f'/results/{self.st.token}/').status_code, 404)
        self.assertNotIn('_auth_user_id', self.client.session)


class RetentionTests(MediaTestCase):
    def test_resume_deleted_after_six_months_inactive_skills_kept(self):
        u = User.objects.create_user('old@x.ca', 'old@x.ca', 'longpass123')
        sp = SkillProfile.objects.create(user=u, source='resume_upload', extracted_skills=['Excel'])
        sp.resume_file.save('r.pdf', ContentFile(b'%PDF-1.4'))
        path = sp.resume_file.path
        self.assertEqual(purge_old_resumes(), 0)  # active now
        long_ago = timezone.now() - timedelta(days=200)
        User.objects.filter(pk=u.pk).update(date_joined=long_ago, last_login=long_ago)
        SkillProfile.objects.filter(pk=sp.pk).update(created_at=long_ago)
        self.assertEqual(purge_old_resumes(), 1)
        sp.refresh_from_db()
        self.assertFalse(sp.resume_file)
        self.assertFalse(os.path.exists(path))
        self.assertEqual(sp.extracted_skills, ['Excel'])


class OrphanResumeTests(MediaTestCase):
    """Deleting a member or a skill profile any other way (e.g. the admin) still removes the file."""
    def _profile(self):
        u = User.objects.create_user('c@x.ca', 'c@x.ca', 'longpass123')
        sp = SkillProfile.objects.create(user=u, source='resume_upload')
        sp.resume_file.save('r.pdf', ContentFile(b'%PDF-1.4'))
        return u, sp, sp.resume_file.path

    def test_deleting_the_user_removes_the_file(self):
        u, sp, path = self._profile()
        u.delete()
        self.assertFalse(os.path.exists(path))

    def test_deleting_the_skill_profile_removes_the_file(self):
        u, sp, path = self._profile()
        sp.delete()
        self.assertFalse(os.path.exists(path))
        self.assertTrue(User.objects.filter(pk=u.pk).exists())


class UploadValidationTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        from django.core.management import call_command
        call_command('seed_jobs', verbosity=0)
        self.u = User.objects.create_user('u@x.ca', 'u@x.ca', 'longpass123', first_name='Ude')
        Profile.objects.create(user=self.u)
        self.client.force_login(self.u)

    def upload(self, name, data, content_type):
        return self.client.post('/resume/', {'mode': 'upload',
                                             'resume': SimpleUploadedFile(name, data, content_type=content_type)})

    def test_word_docx_resume_is_read(self):
        data = docx_bytes(['Relationship Officer, First Bank', 'Transaction monitoring and KYC'])
        self.assertEqual(sniff_type(io.BytesIO(data)), 'docx')
        self.assertIn('KYC', extract_text_from_docx(io.BytesIO(data)))
        r = self.upload('cv.docx', data, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        self.assertEqual(r.status_code, 302)
        sp = SkillProfile.objects.get(user=self.u)
        self.assertIn('Transaction monitoring', sp.extracted_skills)
        self.assertTrue(sp.resume_file.name.endswith('.docx'))

    def test_old_doc_refused_with_honest_message(self):
        r = self.upload('cv.doc', b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1' + b'\x00' * 100, 'application/msword')
        self.assertContains(r, 'older Word file (.doc)')
        self.assertFalse(SkillProfile.objects.exists())

    def test_disguised_file_refused_whatever_the_browser_says(self):
        r = self.upload('cv.pdf', b'<html><script>alert(1)</script>', 'application/pdf')
        self.assertContains(r, 'a PDF or Word (.docx) document, so we can')
        self.assertFalse(SkillProfile.objects.exists())

    def test_trust_screen_shown_before_upload(self):
        r = self.client.get('/resume/')
        self.assertContains(r, 'What happens to your resume')
        self.assertContains(r, 'never charge you for a job')  # footer, on every page


class IntroductionConsentTests(TestCase):
    def make(self, email, **kw):
        u = User.objects.create_user(email, email, 'longpass123')
        t = TalentProfile(user=u, province='AB', work_authorized=kw.pop('work_authorized', True))
        t.opt_in(); t.save()
        if kw.get('stale'):
            TalentProfile.objects.filter(pk=t.pk).update(last_confirmed_at=timezone.now() - timedelta(days=91))
            t.refresh_from_db()
        return t

    def test_no_introduction_on_stale_consent_or_unconfirmed_work_authorization(self):
        from django.core.exceptions import ValidationError
        role = EmployerRole.objects.create(company='Acme', title='Bookkeeper')
        ok = self.make('ok@x.ca')
        stale = self.make('stale@x.ca', stale=True)
        unauth = self.make('unauth@x.ca', work_authorized=None)
        Introduction(talent=ok, role=role).full_clean()
        for t in (stale, unauth):
            with self.assertRaises(ValidationError):
                Introduction(talent=t, role=role).full_clean()
        self.assertEqual(list(Introduction.eligible_talent()), [ok])
