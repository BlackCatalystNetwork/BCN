"""Design rules for every template (UI audit, 2026-10-24): no generic "AI-made" styling.

The list is short on purpose. Each pattern below is decoration with no job on these screens; the
audit in the BCN App project explains each one. If a screen truly needs one, change the rule here
and say why in CLAUDE.md, so the next person knows it was a choice.
"""
import re
from pathlib import Path

from django.test import SimpleTestCase

TEMPLATES = Path(__file__).resolve().parent.parent
BANNED = {
    'linear-gradient': 'gradient fill: use one solid brand colour',
    'bg-gradient-': 'gradient fill: use one solid brand colour',
    'backdrop-blur': 'frosted glass: use a solid surface',
    'group-hover:translate': 'sliding hover arrow: change colour only',
    'hover:shadow': 'glow on hover: change colour only',
    'transition-all': 'animates layout: use transition-colors',
    ' infinite': 'looping animation: nothing on these screens loops',
}


def template_files():
    return [p for p in TEMPLATES.rglob('templates/**/*.html')]


# Tracked caps stay allowed for the footer's column labels, which match the main website's footer
HEADING_CAPS = re.compile(r'<h[1-6][^>]*uppercase tracking')


ARROW_PATH = 'M5 12h14m-7-7 7 7-7 7'
FORWARD_BUTTON = 'bg-bcn-green hover:bg-bcn-green-dark'
TEXT_FIELD = re.compile(r'placeholder-slate|focus:border-bcn-green')


class DesignRulesTests(SimpleTestCase):
    def test_templates_found(self):
        self.assertGreater(len(template_files()), 20)

    def test_no_banned_patterns(self):
        problems = []
        for path in template_files():
            for n, line in enumerate(path.read_text().splitlines(), 1):
                for pattern, why in BANNED.items():
                    if pattern in line:
                        problems.append(f'{path.relative_to(TEMPLATES)}:{n}: {why}')
                if HEADING_CAPS.search(line):
                    problems.append(f'{path.relative_to(TEMPLATES)}:{n}: all-caps heading: use sentence case')
        self.assertEqual(problems, [])

    def test_entrance_animation_is_a_plain_fade_and_respects_reduced_motion(self):
        css = (TEMPLATES / 'static' / 'css' / 'input.css').read_text()
        keyframes = re.search(r'@keyframes fade-in \{(.*?)\}\s*\}', css, re.S).group(1)
        self.assertNotIn('transform', keyframes)
        self.assertIn('prefers-reduced-motion', css)

    def test_css_is_built_not_compiled_in_the_browser(self):
        # Tailwind's CDN compiler is for prototypes; pages load the CSS that deploy/build_css.sh builds
        base = (TEMPLATES / 'templates' / 'base.html').read_text()
        self.assertNotIn('cdn.tailwindcss.com', base)
        self.assertIn("{% static 'css/app.css' %}", base)
        update = (TEMPLATES / 'deploy' / 'update.sh').read_text()
        self.assertLess(update.index('build_css.sh'), update.index('migrate'))
        self.assertLess(update.index('build_css.sh'), update.index('collectstatic'))

    def test_landing_headline_is_one_colour(self):
        landing = (TEMPLATES / 'templates' / 'screens' / 'landing.html').read_text()
        h1 = landing[landing.index('<h1'):landing.index('</h1>')]
        self.assertNotIn('<span', h1)

    def test_arrows_only_on_forward_buttons(self):
        # Banks, 2026-10-26: an arrow means "go on to the next step", so it sits only on a filled green button
        problems = []
        for path in template_files():
            lines = path.read_text().splitlines()
            for n, line in enumerate(lines):
                if '←' in line:
                    problems.append(f'{path.relative_to(TEMPLATES)}:{n + 1}: back arrow')
                if '→' in line or ARROW_PATH in line:
                    if not any(FORWARD_BUTTON in prev for prev in lines[max(0, n - 3):n + 1]):
                        problems.append(f'{path.relative_to(TEMPLATES)}:{n + 1}: arrow outside a forward button')
        self.assertEqual(problems, [])

    def test_text_fields_use_the_small_radius(self):
        # Banks, 2026-10-26: smaller rounding on input boxes only; buttons keep theirs
        problems = []
        for path in template_files():
            for n, line in enumerate(path.read_text().splitlines(), 1):
                if TEXT_FIELD.search(line) and re.search(r'rounded-(xl|2xl|3xl|full)\b', line):
                    problems.append(f'{path.relative_to(TEMPLATES)}:{n}')
        self.assertEqual(problems, [])

    def test_display_preferences_have_native_controls_and_local_script(self):
        base = (TEMPLATES / 'templates' / 'base.html').read_text()
        panel = (TEMPLATES / 'templates' / 'components' / 'display_preferences.html').read_text()
        script = (TEMPLATES / 'static' / 'js' / 'theme.js').read_text()
        css = (TEMPLATES / 'static' / 'css' / 'input.css').read_text()
        self.assertIn('components/display_preferences.html', base)
        self.assertIn('blackcatalystnetwork.ca/accessibility/', base)
        for field in ('theme', 'text', 'contrast', 'motion'):
            self.assertIn(f'data-display-field="{field}"', panel)
        self.assertIn('data-display-reset', panel)
        self.assertIn('bcn-display-v1', script)
        self.assertIn('bcn-theme', script)
        self.assertIn('prefers-color-scheme', script)
        for attr in ('data-text-size', 'data-high-contrast', 'data-reduce-motion'):
            self.assertIn(attr, css)
        self.assertNotIn('fetch(', script)
