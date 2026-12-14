import html
import json
import re

from django.test import TestCase

from .faq import LANDING_FAQ


def ld_blocks(page):
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]


class FaqAndSchemaTests(TestCase):
    """AEO/SEO handover (2026-10-24): FAQ copy and schema.org data."""

    def setUp(self):
        self.page = self.client.get('/').content.decode()

    def test_faq_schema_matches_the_visible_questions_word_for_word(self):
        faq = [b for b in ld_blocks(self.page) if b.get('@type') == 'FAQPage'][0]
        pairs = [(q['name'], q['acceptedAnswer']['text']) for q in faq['mainEntity']]
        self.assertEqual(pairs, LANDING_FAQ)
        for question, answer in LANDING_FAQ:
            self.assertIn(html.escape(question), self.page)
            self.assertIn(html.escape(answer), self.page)

    def test_footer_links_to_the_faq_on_every_page(self):
        self.assertIn('<section id="faq"', self.page)
        for path in ('/', '/careers/emerging/', '/privacy/'):
            self.assertIn('href="/#faq"', self.client.get(path).content.decode())

    def test_faq_follows_the_locked_rules(self):
        text = ' '.join(q + ' ' + a for q, a in LANDING_FAQ)
        self.assertNotIn('3,000', text)  # no community figure on the homepage (Banks, 2026-10-22)
        self.assertNotIn('Calgary', text)  # BCN is national; Calgary is incorporation only
        self.assertIsNone(re.search(r'\$|\bsalar|\d+ ?%|in demand|guaranteed', text, re.I))
        # Canadian-headquartered employers aren't shown anywhere (international only, 2026-10-23)
        self.assertNotIn('listed separately', text)

    def test_organization_schema_is_in_the_head_of_every_page(self):
        for path in ('/', '/careers/emerging/', '/privacy/'):
            page = self.client.get(path).content.decode()
            head = page[:page.index('</head>')]
            org = ld_blocks(head)[0]['@graph'][0]
            self.assertEqual((org['@type'], org['name']), ('Organization', 'Black Catalyst Network'))
            self.assertTrue(org['url'].endswith('/'))
            self.assertEqual(org['email'], 'info@blackcatalystnetwork.ca')

    def test_homepage_has_its_own_description(self):
        self.assertIn('<meta name="description" content="Find Canadian jobs that match your international experience.', self.page)

    def test_organization_matches_the_website_and_has_no_street_address(self):
        # Same Organization as the website's src/seo.ts (Banks, 2026-12-05): city, province and country only
        org = ld_blocks(self.page)[0]['@graph'][0]
        self.assertEqual(org['legalName'], 'Black Catalyst Network Inc.')
        self.assertEqual(org['alternateName'], ['BCN', 'BCN Talent'])
        self.assertEqual(org['founder']['@type'], 'Person')
        self.assertEqual(org['areaServed'], {'@type': 'Country', 'name': 'Canada'})
        self.assertEqual(sorted(org['address']), ['@type', 'addressCountry', 'addressLocality', 'addressRegion'])

    def test_organization_lists_confirmed_profiles_only(self):
        org = ld_blocks(self.page)[0]['@graph'][0]
        self.assertEqual(org['sameAs'], ['https://www.linkedin.com/company/black-catalyst-network/',
                                         'https://www.facebook.com/Blackcatalystnetwork', 'https://x.com/blackcatalystIn',
                                         'https://www.instagram.com/blackcatalystnetwork', 'https://www.youtube.com/@BlackCatalystNetwork',
                                         'https://www.youtube.com/channel/UC8gldfwmjSV3zVTc_AdBaRA'])
