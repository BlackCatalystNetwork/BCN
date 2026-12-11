"""Accessibility fixes and light/dark mode (Banks, 2026-12-11).

From the Dec 11, 2026 accessibility check of the live app: every page needs
one h1, the repeated "Careers page" links need the employer name for screen
readers, and the landing step numbers must not be announced twice. Dark mode
opens on the visitor's system setting, the header toggle overrides it, and
the choice is remembered.
"""
import re
from pathlib import Path

from django.test import SimpleTestCase

APP = Path(__file__).resolve().parent.parent


def read(*parts):
    return APP.joinpath(*parts).read_text()


class HeadingTests(SimpleTestCase):
    def test_every_screen_template_has_an_h1(self):
        problems = []
        for path in sorted(APP.glob('templates/screens/*.html')):
            if '<h1' not in path.read_text():
                problems.append(path.name)
        self.assertEqual(problems, [])

    def test_careers_page_links_name_the_employer(self):
        for parts in [('templates', 'screens', 'hiring_from_canada.html'),
                      ('directory', 'templates', 'directory', 'directory.html')]:
            html = read(*parts)
            self.assertIn('Careers page<span class="sr-only"> for {{ e.name }}', html)
            self.assertNotIn('>Careers page<span class="sr-only"> (opens', html)

    def test_landing_step_numbers_announced_once(self):
        landing = read('templates', 'screens', 'landing.html')
        self.assertIn('aria-hidden="true">{{ forloop.counter }}', landing)

    def test_footer_contact_links_are_tappable(self):
        base = read('templates', 'base.html')
        self.assertIn('href="mailto:info@blackcatalystnetwork.ca"', base)
        self.assertIn('href="tel:+1-403-889-4257"', base)


class DarkModeTests(SimpleTestCase):
    def test_theme_script_loads_before_paint_and_is_same_site(self):
        base = read('templates', 'base.html')
        self.assertIn("""<script src="{% static 'js/theme.js' %}"></script>""", base)
        # In <head>, before the body, so there is no flash of the wrong theme
        self.assertLess(base.index('js/theme.js'), base.index('<body'))

    def test_toggle_in_header_with_pressed_state(self):
        base = read('templates', 'base.html')
        self.assertIn('components/theme_toggle.html', base)
        toggle = read('templates', 'components', 'theme_toggle.html')
        self.assertIn('data-theme-toggle', toggle)
        self.assertIn('aria-pressed', toggle)
        self.assertIn('aria-label="Dark mode"', toggle)
        self.assertIn('min-h-11', toggle)  # 44px tap target

    def test_theme_script_follows_system_and_remembers_choice(self):
        js = read('static', 'js', 'theme.js')
        self.assertIn('prefers-color-scheme: dark', js)
        self.assertIn('localStorage', js)
        self.assertIn("classList.toggle('dark'", js)

    def test_dark_css_covers_surfaces_text_and_motion(self):
        css = read('static', 'css', 'input.css')
        self.assertIn('html.dark body', css)
        self.assertIn('html.dark .bg-white', css)
        self.assertIn('html.dark .text-bcn-navy', css)
        self.assertIn('color-scheme: dark', css)
        # Theme transition only for people who have not asked for less motion
        self.assertRegex(css, re.compile(
            r'@media \(prefers-reduced-motion: no-preference\) \{[^}]*transition',
            re.S))
