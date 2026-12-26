---
name: Black Catalyst Network
description: Career tools and community for Black professionals and skilled newcomers in Canada
colors:
  navy: "#032742"
  green-dark: "#1f7b44"
  green-darker: "#17613a"
  green-light: "#65bc46"
  gold: "#f2af32"
  blue: "#0579ac"
  brown: "#75441b"
  white: "#ffffff"
  page-app: "#f5f7f6"
  tint-green: "#eef7ea"
  tint-gold: "#fdf4e3"
  line: "#d9e2dd"
  field-edge: "#7d8c98"
  muted: "#4a5d6c"
  grey-small: "#5b6779"
typography:
  display:
    fontFamily: "Outfit, Archivo, system-ui, sans-serif"
    fontSize: "clamp(2rem, 5vw, 3.25rem)"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Outfit, Archivo, system-ui, sans-serif"
    fontSize: "clamp(1.5rem, 3vw, 2.125rem)"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Outfit, Archivo, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  field: "8px"
  card: "14px"
  pill: "999px"
spacing:
  gutter: "20px"
  card: "28px"
  section: "72px"
  max-width: "1120px"
components:
  button-primary:
    backgroundColor: "{colors.green-dark}"
    textColor: "{colors.white}"
    rounded: "{rounded.pill}"
    padding: "0.75em 1.4em"
  button-primary-hover:
    backgroundColor: "{colors.navy}"
  button-on-navy:
    backgroundColor: "{colors.gold}"
    textColor: "{colors.navy}"
    rounded: "{rounded.pill}"
  card:
    backgroundColor: "{colors.white}"
    rounded: "{rounded.card}"
    padding: "{spacing.card}"
  text-field:
    backgroundColor: "{colors.white}"
    textColor: "{colors.navy}"
    rounded: "{rounded.field}"
  footer:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.white}"
---

# Design System: Black Catalyst Network

This file is the BCN look in one place, for any person or AI tool (Claude, Gemini, Lovable, Canva) that builds a BCN page, email, deck or screen. The same file lives in both repos: `BlackCatalystNetwork/BCN` (career app, Django + Tailwind) and `BlackCatalystNetwork/BCN-website` (Astro). Change both together.

It describes BCN's own brand. It is not borrowed from any other company's design system. Where it and the code disagree, the code and its tests win (`core/test_design_rules.py` in the app, `npm test` on the website): fix this file to match. Banks (Adebanke "Banks" Falade, founder) makes the final call on every design decision.

## Overview

**Creative North Star: "The career desk"**

A calm, practical desk where a Black professional new to Canada gets straight answers about their next job. White pages, navy words, one green button that says what happens next. The brand colours (green, gold, blue, brown) show up as small signals: a stripe under the menu, a line on top of the footer, the top edge of a card. They are never washes, glows on photos or gradients on text.

Every screen should make sense in the first glance: a plain headline, the one action, and proof that it works (a real sample result, a member story, a named source). Nothing on the page is there to look busy.

**Key characteristics:**
- Green-led on white. Navy text, dark green actions, gold only as a small accent.
- Sentence case everywhere: menus, headings, buttons. Names keep their capitals (BCN Talent, Canada).
- Clear screens: a heading, the controls and their labels. No taglines, eyebrow labels, helper text or secondary labels; if a screen needs them, fix the layout.
- Real people in plain photos. No overlays, no text on images, no stock model presented as a member or as Banks.
- Canadian terms and spelling of the words people search for in Canada (resume, not CV; no "at-will" or 401k).

## Colors

The palette comes from BCN's brand guide (green-led on white). Six brand colours, used by role.

### Primary
- **Navy** (#032742): all body text and headings on light surfaces, the footer, the `.feature` page header band on the website.
- **Dark green** (#1f7b44): primary buttons, text links in the app, focus rings on light surfaces, the active menu underline. Hover goes to #17613a in the app and to navy on the website.

### Secondary
- **Light green** (#65bc46): the first block of the brand stripe, card top edges, the avatar circle. Never text on white (fails contrast).
- **Gold** (#f2af32): small accents only. The brand stripe, the footer's top line, the short line under section headings, the main button on navy, focus rings on navy. Never text on white.

### Tertiary
- **Blue** (#0579ac) and **brown** (#75441b): sparingly. The third and fourth stripe blocks and card edges. Blue is the website's link colour on white.

### Neutral
- **White** (#ffffff): website page and every card.
- **App page** (#f5f7f6): the career app's background.
- **Tints** (#eef7ea pale green, #fdf4e3 pale gold): website bands alternate between them.
- **Line** (#d9e2dd): card and divider borders.
- **Field edge** (#7d8c98): text field borders, at least 3:1 against the page.
- **Muted** (#4a5d6c) and **small grey** (#5b6779): secondary text. Small grey text never goes lighter than #5b6779.

### Dark mode (website and career app)
Navy surfaces (#081f36 page, #0b2c4a cards), light text (#eaf2f8), green text lightened to #5cc98a. The rules live in the app’s `static/css/input.css` and the website’s `src/styles/global.css`; verify contrast on each actual surface.

### Named rules
**The small-gold rule.** Gold and light green are accents, never text on white.
**The one-colour headline rule.** A headline is one colour. No coloured word, no gradient text.
**The AA rule.** Body text 4.5:1, large text and field edges 3:1, on the surface they actually sit on.

## Typography

**Headings:** Outfit (500 to 700). **Body:** Archivo (400 to 700, stretched to 105%). Both are free stand-ins for the brand guide's Grift and Aktiv Grotesk Extended, which BCN has no web licence for. Don't load Grift or Aktiv on the web until Banks buys a licence. Fonts are self-hosted (`public/fonts`, `static/fonts`), never from Google, so the Content-Security-Policy stays `'self'`.

### Hierarchy
- **Display** (Outfit 700, clamp 2 to 3.25rem, line-height 1.15, -0.01em): page headline, one per page.
- **Headline** (Outfit 700, clamp 1.5 to 2.125rem): section headings. On the website they get a short gold line under them.
- **Title** (Outfit 600, 1.25rem): card and item titles.
- **Body** (Archivo 400, 17px on the website, 16px in the app, line-height 1.6): reading lines about 68 characters wide at most.
- **Label** (Archivo 500, 14px): form labels and small links. Nothing functional below 12px.

Headings use `text-wrap: balance`, paragraphs `text-wrap: pretty`, so no line ends on one stranded word.

## Layout

- Content width 1120px with 20px side padding. Reading text sits in a narrower column (about 720px).
- Website sections are 72px tall bands; tinted bands alternate pale green and pale gold.
- Two-column photo splits (`.photo-split`) stack on phones under 760px.
- Card grids use `repeat(auto-fit, minmax(250px, 1fr))` with a 20px gap.
- The app is a narrow single column (max-w-3xl or smaller) built for phones first; tap targets are at least 44px.
- Headers must fit a 320px phone screen without cutting anything off.

## Elevation & Depth

Mostly flat. Cards on the website carry a soft navy-tinted shadow (`0 10px 30px rgba(3,39,66,0.08)`) and lift 4px on hover; app cards are flat with a 1px line border. The website's navy page header may have soft gold and green glows behind the text (Banks, 2026-12-05), never on a photo and never elsewhere. No frosted glass, no coloured glows around buttons, no hover glows in the app.

## Shapes

- Buttons: full pills on the website and in the app header; the app's in-page buttons use a 12px radius (`rounded-xl`).
- Cards: 14px on the website, 12px (`rounded-xl`) in the app.
- Text fields: the small radius only (8px, `rounded-lg`). Buttons keep theirs.
- Photos: 14px radius, always 4:3, focus a little above centre so faces stay in.
- Coloured card edges are drawn inside the card (`box-shadow: inset`), so they stay an even strip that follows the rounded corner.

## Components

- **Header:** white, logo left, sentence-case links, one green pill button ("Career app" on the website, "Sign in" in the app). A four-block brand stripe sits under it: light green, gold, blue, brown. On phones the website uses a menu button; the app's light/dark switch shows its icon only.
- **Primary button:** dark green fill, white text, navy on hover; gold fill with navy text on a navy band. An arrow (→) appears only on a filled green button that moves the person forward. Never a back arrow.
- **Ghost button:** transparent with a green (or white, on navy) border.
- **Card:** white, rounded, with a coloured top edge that cycles green, gold, blue, brown (website) or a band-coloured left edge on match cards (app: green strong, gold close, grey below). No cards inside cards.
- **Score bar:** solid fill by band (green strong, gold close, grey below), never a gradient.
- **Text field:** white, 1px field-edge border, 8px radius, green border on focus.
- **Focus ring:** 3px outline, 2px offset, dark green on light surfaces and gold on navy.
- **Footer:** navy with a gold top line, the white logo, the BEBC emblem with #B8001, the tap-to-call phone, the short land acknowledgement and "Support BCN". Same in the app and on the website.
- **Waiting states:** show the work, not a spinner. When the app is busy (reading a resume), say what it is doing in plain steps.

## Do's and Don'ts

### Do:
- **Do** use navy (#032742) for text and dark green (#1f7b44) for the one main action on a screen.
- **Do** show proof on the first screen: a sample result, a real member story by role only, or a named source.
- **Do** write sentence case and plain Canadian English.
- **Do** say "of the newer members we surveyed" next to any survey percentage, and use 60% for underemployment.
- **Do** keep motion to one plain fade or a 4px card lift, and turn it off for people who ask for less motion.
- **Do** check new screens at 320px and 375px wide, and for 4.5:1 text contrast.

### Don't:
- **Don't** use gradients on fills or text, frosted glass, hover glows, looping or bouncing animation, or `transition-all`.
- **Don't** put gold or light green text on white.
- **Don't** add eyebrow labels, taglines, helper text, "Optional" tags or all-caps headings.
- **Don't** put overlays, gradients or text on photos, or show licensed or out-of-scope work (healthcare, construction, trades).
- **Don't** use another brand's palette, fonts or theme, or an AI tool's default theme. BCN's look comes from this file.
- **Don't** invent figures, names, partners or results. Only facts Banks has cleared go on a page.
- **Don't** load scripts, fonts or embeds from another site without adding them to the Content-Security-Policy first.

## Webinar flyers and photos

Webinar flyers follow the template of the January 2027 set, so a run of them reads as BCN at a glance:
- 640x800 (4:5), one solid brand background per flyer: navy, dark green, blue or brown. No gradients.
- White headline with the key words on a gold block; the date and time in a box, always in Alberta time.
- The speaker as a cut-out photo with their name and role (no photo for a speaker who presents off camera).
- One gold "Sign up free" button, the BCN mark, and blackcatalystnetwork.ca. Say "online", never the meeting tool, and never print the meeting link.

Photos:
- Each guide has its own cover, never another guide's (1200x675 JPEG, under ~150 KB; `npm test` checks this).
- Alt text says what is in the photo, not a mood or a story ("a person at a laptop", not "a smiling member"). Check it against the photo.
- No stock face next to member stories: use hands, a scene or no photo, so no model reads as a member.
- The career app uses no stock photos: sample results and the product itself carry the screens.

## Homepage and career results layout

The job-seeker homepage is the editorial entry point to BCN. Its navy hero uses an edge-to-edge, unfiltered existing photo, a large single-colour headline (up to 4.25rem), the existing gold primary action, and a quieter underlined secondary action. The career journey and four free tools use flat bordered cards on warm white (#faf9f6), rather than deep shadows or a second image beside the tools. Their headings do not need the decorative gold underline. All other page templates retain the general design rules above.

The career app landing page gives the existing sample result a pale green backdrop (navy-tinted in dark mode). The results screen has a wider, maximum 1200px layout: actual role matches on the left, existing contextual next steps and report/share controls on the right at 960px and above, in that same reading order as a single column below 960px. A navy next-step panel uses gold for its single contextual action. The existing header supplies navigation; do not duplicate it in a sidebar. Match percentages, warnings, licensing caveats, skills controls, and consent/opt-in behaviour are unchanged. No fictional results or placeholder marks go into production.

Both products retain their official existing logo assets and locally hosted Outfit and Archivo until the licensed brand fonts are available. The visual changes do not introduce third-party assets or tracking.

## Display and accessibility preferences

Both the public website and career app offer the same native, keyboard-operable display controls in the footer, linked from the website menu and the signed-in app menu. The app also retains its existing quick light/dark toggle. Theme defaults to the device setting; explicit choices, text size (100%, 112.5%, 125%), increased contrast and reduced motion are stored in browser localStorage under bcn-display-v1. Previous app bcn-theme choices migrate on the first change. Reset returns to system theme and default text/contrast/motion; operating-system reduced motion is always respected. No preferences are sent to BCN or shared across origins. No account or tracking changes.

The website uses dark palette variables and the existing white logo asset; fixed navy bands and gold actions remain brand-consistent. High contrast is an additional display aid, not a claim of full accessibility. The accessibility statement and feedback route are at /accessibility/ on the website and linked from both products. Verify real pages with keyboard, browser zoom, screen reader and light/dark/high-contrast states, including 320px mobile; WCAG 2.2 AA remains a goal until a full audit establishes conformance.
