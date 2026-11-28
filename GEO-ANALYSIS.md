# PrepNSCT GEO / AI Search Review

Reviewed: 2026-11-28

Live site: <https://prepnsct.vercel.app/>

This is an evidence-based technical and content-readiness review, not a
prediction of rankings or citations. Search engines and LLMs decide
independently what to index, cite, or mention.

## GEO readiness score: 62/100

Heuristic score using citability (25%), structure (20%), multimodal content
(15%), authority signals (20%), and technical accessibility (20%). It is not a
Google score or an internal LLM metric.

## Platform breakdown

| Surface | Readiness | Evidence and limitation |
|---|---:|---|
| Google AI Overviews | 62/100 | Pages are crawlable, self-canonical, and in the sitemap. Actual Google index status needs Search Console URL Inspection. |
| ChatGPT Search | 55/100 | Public pages return HTTP 200 to a GPTBot user-agent and contain server-rendered content. External citation signals were not measured. |
| Perplexity | 55/100 | The wildcard robots rule allows crawlers, and study pages are server-rendered. External citation signals were not measured. |

Platform scores are qualitative estimates, not measured visibility.

## AI crawler access

- `robots.txt` allows all crawlers by default and disallows `/dashboard/`.
- The sitemap is available at `/sitemap.xml` and lists 19 indexable pages.
- The homepage, About page, and a subject page returned HTTP 200 when fetched as GPTBot.
- The private progress dashboard is intentionally `noindex` and disallowed in robots.txt.

## `llms.txt` status

It was absent during the initial live check. A generated `/llms.txt` has been
added as optional context for systems that choose to read it. Google says this
file is not required and does not improve Google Search visibility or rankings;
no major LLM search system's use of the file was verified.

## Brand and authority signals

The About page links to X, Facebook, and LinkedIn profiles. Independent brand
mentions, Wikipedia/Wikidata presence, and citations by other sites were not
verified in this review. A real author biography, editorial review details,
and trustworthy source citations could strengthen reader trust; do not invent
credentials or affiliations.

## Passage citability

- The homepage presents concrete scope: 2,096 MCQs, 10 areas, and 119 named topics.
- Subject pages include answers and explanations in HTML; the Programming page
  contained 223 question-and-explanation entries in the live response.
- The homepage and exam guide have direct question-and-answer sections.
- The key limitation is source attribution: cite the official syllabus or
  primary references where appropriate, and identify which material is
  independently prepared.
- No fixed passage word count was imposed. Google does not require special
  AI-oriented chunking.

## Structure and rendering

Generated pages include titles, descriptions, self-canonical URLs, headings,
internal navigation, and static HTML content. Subject MCQs and explanations
are server-rendered. The Practice page's interactive set builder relies on
JavaScript, but the subject pages provide crawlable question content.

## Structured data

The homepage has `WebSite`, `EducationalOrganization`, and `FAQPage` JSON-LD.
The organization data now includes its public description, email, and phone.
FAQ markup is retained for semantic context; Google no longer provides FAQ
rich results broadly, so this is not presented as a rich-result or AI-citation
shortcut. No author credentials were added because they were not provided.

## Highest-impact next steps

1. Use Google Search Console URL Inspection to confirm important pages are
   indexed; submit the existing sitemap if it is not already submitted.
2. Verify Bing Webmaster Tools coverage, since Bing indexation can affect
   Copilot discovery.
3. Add accurate author/reviewer information and primary-source citations where
   the owner can substantiate them.
4. Keep the syllabus, question explanations, and exam guidance accurate; use
   visible update dates only when content was actually reviewed.
5. Build genuine external recognition through useful work and real references;
   do not buy or manufacture mentions.

## Content recommendations

- Keep answers and explanations directly beside their questions, as the
  subject pages already do.
- Link syllabus claims to the relevant official source when its exact URL and
  version can be confirmed.
- Add a transparent author/reviewer biography only after the owner supplies
  accurate background details.
- Do not rewrite pages solely to fit an arbitrary word count or add AI-specific
  phrasing.

## Sources

- [Google AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
- [Google guidance on creating helpful, reliable, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- Live site pages, sitemap, robots.txt, and GPTBot user-agent fetches checked
  on 2026-11-28.
