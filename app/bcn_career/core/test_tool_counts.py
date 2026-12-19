"""Free tool use counts (SEO remediation, Banks 2026-12-14): finished resume checks and template
downloads are counted as daily totals only, the same privacy rule as the page-view counts. Nothing
about the visitor and nothing from any resume is stored."""
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from .models import ToolUseDaily
from .test_resume_check import DOCX, docx_bytes
from .views import RESUME_DOWNLOADS


class ToolUseCountTests(TestCase):
    def test_finished_resume_check_counts_once_and_keeps_nothing(self):
        r = self.client.post('/careers/resume-check/', {
            'resume': SimpleUploadedFile('cv.docx', docx_bytes(['Ada Lovelace', 'ada@example.com']), DOCX)})
        self.assertEqual(r.status_code, 200)
        [row] = ToolUseDaily.objects.all()
        self.assertEqual((row.event, row.detail, row.count), ('resume_check', '', 1))
        fields = {f.name for f in ToolUseDaily._meta.get_fields()}
        self.assertEqual(fields, {'id', 'event', 'detail', 'date', 'count'})

    def test_failed_check_is_not_counted(self):
        self.client.post('/careers/resume-check/', {
            'resume': SimpleUploadedFile('cv.pdf', b'<html>', 'application/pdf')})
        self.client.post('/careers/resume-check/', {})
        self.assertFalse(ToolUseDaily.objects.exists())

    def test_template_download_counts_then_sends_the_file(self):
        for d in RESUME_DOWNLOADS:
            r = self.client.get(f"/careers/resume-template/download/{d['slug']}/")
            self.assertEqual(r.status_code, 302, d['slug'])
            self.assertTrue(r['Location'].endswith(d['file']), d['slug'])
        rows = {r.detail: r.count for r in ToolUseDaily.objects.filter(event='template_download')}
        self.assertEqual(rows, {d['slug']: 1 for d in RESUME_DOWNLOADS})
        self.client.get(f"/careers/resume-template/download/{RESUME_DOWNLOADS[0]['slug']}/")
        self.assertEqual(ToolUseDaily.objects.get(detail=RESUME_DOWNLOADS[0]['slug']).count, 2)

    def test_unknown_download_is_a_404_and_not_counted(self):
        self.assertEqual(self.client.get('/careers/resume-template/download/nope/').status_code, 404)
        self.assertFalse(ToolUseDaily.objects.exists())

    def test_admin_shows_tool_totals(self):
        self.client.get(f"/careers/resume-template/download/{RESUME_DOWNLOADS[0]['slug']}/")
        admin = User.objects.create_superuser('boss@example.com', 'boss@example.com', 'x-Strong-pass-1')
        self.client.force_login(admin)
        html = self.client.get('/admin/core/pageviewdaily/').content.decode()
        self.assertIn('Free tool use, last 30 days', html)
        self.assertIn('Resume template downloads', html)
