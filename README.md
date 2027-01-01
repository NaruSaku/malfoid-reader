# Malfoid Reader

An English comic collection illustrated by [Crepuscule3307](https://x.com/wanruochenhun).

- **Draconia Malfoy and the Boy Who Said No**, based on the [story by nomoontwo_](https://www.wattpad.com/story/416789252-draconia-malfoy-and-the-boy-who-said-no): Chapters **1, 1.1, 2, 2.1, 2.2, 2.3, 2.4, 3, 3.1, 3.2, 4, 4.1, 4.2, 5, 5.1, 5.2, 6, 6.1, 6.2, 6.3, and 7**, with 913 numbered comic pages and twenty-one covers.
- **Flirt** (formerly Year 4), featuring Lyra Malfoy, based on the [story by DodgerWing](https://x.com/DodgerWing/status/2108657501407433152): Chapters **1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, and 21**, with **443 English comic pages and twenty chapter covers**. Chapter 9 includes all 37 approved pages, including the restored dialogue and final page order. Chapter 12 has not been added to this website.

- **Harry Potter and the American Vacation**, based on the [story by ShamashAran](https://x.com/ShamashAran/status/2110889440096690327): Chapters **1 and 2**, with **88 English comic pages and two chapter covers**. Both chapters are available in full; Chapter 2 includes pages 1–42.

Original stories are linked; their full text is not included. Chinese editions, drafts, and production references are excluded.

Flirt Chapter 8 includes its independent cover and complete 21-page English sequence. It is inserted between Chapters 7 and 9. The current production-index hashes are preserved; the artist's request authorizes publishing these versions without changing local production-review records.

Draconia Chapter 6.3, For the Hair, includes 31 story pages, back cover 32, and its independent approved cover. All 33 source images match the latest formal approval records, including the right-hand writing cover and revisions to pages 6–7, 26–28, 30, and 32. Page 31 retains its 1024 × 1728 extended canvas. Original artwork X links remain pending; original-story links use the existing sources. Source PNGs and Chinese editions are not modified.

Flirt Chapter 11 includes its independent cover and complete 21-page English sequence, published at the artist’s request. All 22 images match the current production index, including the latest cover and dungeon artwork. Original artwork X links remain pending.

Flirt Chapter 10 includes its independent cover and complete 18-page English sequence, published at the artist’s explicit request. All 19 images match the current production-index hashes, including the latest seating and lettering revisions. It follows Chapter 9; source PNGs and local review records remain unchanged. Original artwork X links remain pending.

## Website

`site/` contains a complete static website. The homepage lists comics; `comic.html?comic=<id>` displays the selected comic and its chapters; `reader.html` opens its pages. Reading progress is saved independently for each comic. Page-by-page and scrolling reading, full-size enlargement, and light/dark backgrounds are supported.

Each image has a compact caption with its chapter and page number on the left, and **Original post on X** on the right when the exact post is known. The link opens the corresponding artwork post in a new tab. Pages awaiting a post URL remain readable and omit that link. Scrolling mode keeps only a narrow caption strip and a small gap between images.

Existing Draconia reader links without a `comic` parameter keep working, including their page numbers and original reading progress. Draconia page asset paths are preserved.

Published images are WebP quality 92, usually at 1024 × 1536. Approved extended pages retain their full height; Draconia 6.3 page 31 is 1024 × 1728. Larger approved 2:3 images are reduced proportionally to the standard reading size. Only the small chapter-list thumbnails are resized. Source PNGs remain in the local comic project and are not uploaded.

## Manual updates

There is no scheduled scraping, scheduled publishing, or automatic content synchronization. Run the exporter only when you want to publish new approved pages.

1. Keep approved English comic pages in their existing project and chapter folders.
2. Edit the selected comic in `catalog.source.json` to set its last approved page or add a chapter. To add another comic, add a separate entry with its own source folder, asset prefix, credits, and original-story link. This explicit list controls what becomes public; the exporter never discovers drafts automatically.
   Add the matching artwork posts to the chapter's `posts` list: each entry has a Roman-numeral `part`, `firstPage`, `lastPage`, and the artist's exact X post `url`. Page zero means the cover; body pages start at one even for a comic without a cover. Ranges must cover every published image exactly once. If the artist authorizes publishing before a URL is available, mark only those ranges with `"url": null, "pending": true`; their pages omit the X link. Once verified, replace null with the exact URL and remove `pending`, rebuild and manually publish. The builder rejects unmarked missing URLs and overlapping mappings. Post links are curated manually; building never fetches X or adds new pages automatically.
3. Install Pillow if needed: `python3 -m pip install -r requirements.txt`.
4. Run `python3 scripts/build.py --library-root "/absolute/path/to/novels"`. The library root is the folder containing the separate Draconia and Year 4 projects. The default matches the current local folder layout.
5. Run `python3 scripts/verify.py`.
6. For chapters exported to R2, upload the WebPs and verify their public URLs as described below. Review the local preview, then commit and push the catalog and any other release files using GitHub Desktop or Git.
7. If the Pages deployment uses the manual workflow, run **Publish reader** under **Actions**, then **Run workflow**. The website is published only when you explicitly run it.

The exporter requires Python 3.9+ and Pillow. On this Mac, the Codex bundled Python can run the exporter without installing additional packages.

### R2 for new chapters

`r2-media.json` lists the chapters already on GitHub Pages as of release 88. Keep those chapter IDs in `pagesChapters` to retain their original image links. All new chapters export their WebPs into the ignored `.r2-media/` directory. The catalog uses the public image hostname and a SHA-256 of each exported WebP in its URL so revisions get separate cache entries.

Set `publicBaseUrl` to the HTTPS custom hostname on the dedicated R2 bucket. Use a bucket-scoped R2 Object Read & Write token in a local AWS CLI profile. The GitHub workflow only reads public images and does not use your token.

After building and verifying the local export, run the following with the actual bucket name, S3 endpoint and profile. The command writes the WebPs as exported and compares each public image with its catalog hash.

```sh
R2_BUCKET=malfoid-reader-media \
R2_S3_ENDPOINT=https://ACCOUNT_ID.r2.cloudflarestorage.com \
AWS_PROFILE=malfoid-reader-r2 python3 scripts/r2_media.py upload
```

Review the chapter in the local reader once its public images are available. Commit the generated catalog and run **Publish reader** after upload verification succeeds. The workflow checks all referenced R2 URLs again before uploading the Pages artifact.

Flirt Chapter 1 uses original pages 1–4 followed by the latest English pages 5–9 in `中文原图对应版_第05-09页/`. These are English comic images despite the source-folder name. The old twelve-page edition is not part of the current reading sequence. Exact page overrides are recorded in `pageSources`. Flirt Chapter 9 uses the final 37-page sequence in `Year 4/漫画制作/Chapter9/英文彩色漫画/`; page 24 is the approved JPG. The stable `year-4` comic ID, asset paths, reading progress, and comment keys are retained after the rename. New chapter X artwork links are pending and omitted until verified. The original-story link remains the existing DodgerWing source link.

## Local preview

Run `python3 -m http.server 8765 --bind 127.0.0.1 --directory site`, then open `http://127.0.0.1:8765/`.

GitHub Pages must publish the contents of `site/`. When using a custom workflow, configure the repository's **Settings → Pages → Source** as **GitHub Actions**.

## Website analytics

Cloudflare Web Analytics can be added without moving this site or changing its URL. In your Cloudflare account, open **Observability → Analytics → Web analytics**, add the hostname `narusaku.github.io`, then copy the installation snippet. Use its public `data-cf-beacon` site token with `python3 scripts/configure_analytics.py --token <public-site-token>`. This installs the beacon on the collection, comic, and reader pages. Review and run the normal manual publishing workflow. An account API key is not needed and must never be put into the website.

Statistics start after installation and publication; earlier visits cannot be recovered through this integration. The dashboard reports visits, page views, referrers, country, device/browser, and performance. Cloudflare does not expose individual visitor identities or raw GitHub Pages server logs here. It omits query strings, so these basic reports do not separate comics or chapters selected through `?comic=...&chapter=...`. SPA measurement is disabled so reading navigation does not inflate document page-view counts. Browser blockers can prevent measurement, and these numbers are estimates rather than a complete request log.

Cloudflare Web Analytics was enabled on all three page types on October 18, 2026. View the reports in your Cloudflare account under **Observability → Analytics → Web analytics → narusaku.github.io**. The dashboard is private to your account. Changing the token requires running the configuration helper and manually publishing again.

## Reader comments

Comments and reactions use [giscus](https://giscus.app/) and the repository's GitHub Discussions. Reading comments does not require an account; posting requires signing in with GitHub. Each comic's introduction page has a general conversation, and each chapter has its own conversation at the bottom of scrolling mode or after its last page in page mode. Different comics and chapters are kept separate; changing pages or reading mode within a chapter keeps the same discussion.

Public widget settings live in `site/comments.config.js`. Stable discussion keys use the comic/chapter IDs, rather than page URLs or titles. Strict matching prevents similarly named chapters from sharing comments. The iframe loads near the comment section, follows the reading background, and offers a GitHub link if it cannot load. `giscus.json` restricts allowed embedding origins to this site, the giscus configurator, and the local preview. Moderation is done in the repository's **Discussions** tab.

The giscus GitHub App needs metadata read access and Discussions read/write access for `NaruSaku/malfoid-reader`. No personal access token is placed in the website. New discussion threads are created by giscus when the first reader leaves a comment or reaction; installation testing should not post sample comments.

## Credits

This is a noncommercial, AI-assisted Harry Potter fan comic adaptation. Artwork and story credits remain with their respective creators. No general reuse license is granted by this repository.

Flirt chapter covers were added on October22,2026. New links include `edition=2`; old body-page links and saved reading positions are translated once to preserve the same comic page after each cover was inserted. Body page numbering, artwork X links and discussion keys are unchanged.

The approved Flirt Chapter1 left-hand cover repair was saved on October22,2026. Its `coverRevision` selects versioned cover and thumbnail filenames so readers receive the corrected artwork without a stale cached image. The exporter retains this version on subsequent manual builds.

Draconia Chapter3, The Catch, includes46 approved story pages, back cover47 and the independent chapter cover. Page35 uses the formal JPG. Its X artwork URLs are pending; the original chapter link comes from the locally archived Wattpad part1660851417.

Flirt Chapter 13 includes the complete 26-page English sequence and its independent cover, published at the artist’s explicit request on October 25, 2026. Page 20 uses the approved facial revision, page 23 the artist’s selected image, and page 26 the latest END version. Missing X artwork links are pending. The chapter links to the existing original-story source.

Draconia Chapter 3.1, Earmuffs, includes 40 story pages, back cover 41, and its independent chapter cover. Pages 24, 32, 34, and 35 use the latest approved revisions. X artwork links remain pending; the original chapter link uses part 1661375623 from the locally archived Wattpad source.

Draconia’s `novelOnlyChapters` records original chapters confirmed by the artist as not adapted into comics. A separate section below the comic chapter grid lists these chapters in natural order, only through the latest published comic chapter. Chapters 2.1b, 2.5, and 2.6 are currently marked; the notices link to the original novel and are excluded from comic counts, reader navigation, progress, and comments. The exporter preserves this metadata.

American Vacation Chapter 1 was published from the artist’s approved formal English files. Its cover uses the approved clear-face edition; pages 34 and 40 use the approved hand revisions, and pages 41, 45, and 46 use their saved final versions. The 2048×3072 cover is reduced proportionally to the website’s 1024×1536 reading size. New artwork X links are pending. The author’s original-story post is linked; no novel text is hosted.

Draconia Chapter 3.2, Ron’s List, includes 33 story pages, back cover 34, and its independent red-and-gold chapter cover. All 35 formal source images match their approved SHA-256 records. Artwork X links remain pending; the original chapter link uses locally archived Wattpad part 1662264139.

Draconia Chapter 4, Scared, Potter?, includes 54 story pages, back cover 55, and its independent chapter cover. The cover and pages 4, 12, 15, 19, 41, 42, and 55 match their latest approved save records. The original-story link points to the novel directory until its exact chapter URL is available. Artwork X links remain pending.

Draconia Chapter 4.1, You Should Have Been Ours, includes 58 story pages, back cover 59, and its approved independent cover. Pages 16–20 use the saved Luna earring revisions, pages 28/31 use the approved narration revisions, pages 43–57 use the current map classroom artwork, and page 58 uses the approved left-aligned narration. Superseded trophy-room artwork is excluded. Original-story and artwork X chapter links are pending.

All entries in the separate Novel-only chapters section below the adapted comics display the status Not Adapted, including Chapters 2.4a and 4.1b. Explicitly listed omitted chapters stay visible even when their number follows the latest published comic chapter.

Flirt Chapter 14 includes its independent approved cover and the complete 18-page English comic sequence. All 19 source images match the latest saved revision records, including the November 1 house-colour revisions. Artwork X links are pending; the original-story link uses the existing author post. Published at the artist’s explicit request on November 3, 2026.

Draconia Chapter 4.2, Visiting Hours, includes all 54 numbered English pages and its approved independent cover. Source hashes match the saved approval records, including the latest Flint revision on page 32 and height revision on page 53. Original-story and artwork X chapter links are pending. Published at the artist’s explicit request on November 5, 2026.

Draconia Chapter Five, Dementors, includes 76 story pages, back cover 77, and its approved independent movie-poster cover. All 78 source images match the formal approval records, including the approved hood continuity on pages 68–69 and silver phoenix on page 71. Separate unapproved revisions are excluded. Original-story and artwork X chapter links are pending. Published at the artist’s explicit request on November 9, 2026.

Flirt Chapter 15 includes its approved independent cover and the complete 19-page English comic sequence. All 20 source images match the latest saved November 11 versions, including the page 16/18 revisions and the platinum-hair cover. Artwork X links are pending; the original-story link uses the existing author post. Published at the artist’s explicit request on November 11, 2026.

## Chapter likes

Each chapter card also shows its shared like total beneath the cover, beside the chapter/page information. These read-only counts use the same API and stable chapter keys as the reader, refresh when readers return to the list, and do not create votes or browser identifiers. An unavailable count displays an em dash rather than zero.

Every chapter has an independent shared like count in the reader toolbar. Visitors can like or unlike without signing in. One random browser identifier is kept in localStorage, so refreshing, changing pages, and switching reading modes do not add extra votes. Counts are stored by the owner’s Cloudflare Worker and D1 database, separately from GitHub comments and reactions. Clearing browser storage or using another browser creates a different voter; this is a reaction counter rather than a count of verified unique people.

`site/likes.config.js` contains only the public API URL. The application stores a hash of the random identifier, the chapter key, and vote creation time, with no account details or application-level IP/fingerprint collection. Cloudflare’s ordinary platform processing still applies. Failed requests show a retry message rather than a fabricated count. Backend source, schema, deployment notes, and tests are in `services/likes/`.

## Anonymous page comments

Every comic image has its own collapsible, login-free comment panel beneath the caption in both reading modes. A name is optional; comments appear publicly immediately and are kept separate by comic, chapter, and numbered page. Existing GitHub comic/chapter discussions remain available. Comments are plain text, up to 2,000 characters, with basic rate limits and duplicate-request protection.

The owner can manage comments in Cloudflare D1 → malfoid-reader-likes → Explore Data → page_comments. Changing a row’s status to hidden removes it from public view without deleting the record. The application stores public comment data, a hashed random browser identifier, and a daily changing network hash for rate limiting; raw IPs and account details are not stored by application code. Cloudflare’s ordinary platform processing still applies. See services/comments/README.md for moderation, data handling, API details, and tests.

Draconia Chapter 5.1, Top of the Class, includes its approved independent cover and all 47 approved English pages. Source hashes match the formal records, including the latest November 10 revisions to pages 22, 30, and 32. Original artwork post links are pending; the original-story directory remains linked. Released under the artist’s November 12 scheduled publication authorization.

Flirt Chapter 16 includes its independent cover and complete 28-page English sequence, published at the artist’s November 13, 2026 request. It uses the current page 4 JPG replacement, the latest page 6 arm revision, the approved page 14 redraw, and page 28 with the ending marker. Original artwork post links remain pending. Chapter-list titles continue to display chapter numbers without summaries.

Draconia Chapter 5.2, The Firebolt Feud, includes its approved independent cover and all 39 approved English pages. Source hashes match the latest saved formal versions, including the November 12 chair revisions to pages 10–12 and November 13 caption revisions to pages 31–32. Original artwork post links remain pending. Published at the artist’s November 13, 2026 request.

Flirt Chapter 17 includes its newly designed cover and complete 24-page English sequence, published at the artist’s request. All source hashes match the current saved versions, including the latest revisions to pages 12, 22, and 24. Original artwork post links remain pending.

Flirt Chapter 18 includes its current series cover and complete 22-page English sequence, published at the artist’s November 15, 2026 request. Page 21 uses the current JPG with completed dialogue, replacing the blank-balloon PNG in the production index. Pages 18, 19, and 22 use the latest saved revisions. Original artwork post links remain pending.

Flirt Chapter 2 includes all 20 current English pages, inserted after Chapter 1 at the artist’s November 15, 2026 request. It uses the saved page 2/8/9/11 repairs and restored page 13/14/18 originals. Its approved independent cover and matching thumbnail are now included. Original artwork post links remain pending.

The artist approved Flirt Chapter 2’s entire freshly drawn cover on November 15, 2026. The exact approved PNG was saved locally before publishing web copies. Chapter 2 now uses edition 3 links; earlier edition 2 URLs and saved positions move forward by one image to preserve the same body page. Other Flirt chapters keep edition 2. Body page numbers and per-image comment keys remain unchanged.

Flirt Chapter 19 includes its independent cover and complete 26-page English sequence, published at the artist’s November 16, 2026 request. Every selected source matches the current production hashes, including the latest page 24 balloon revision and page 26 ending marker. Original artwork post links remain pending. Chapter 2’s approved cover, edition 3 links and progress compatibility are preserved.

Flirt Chapter 3 includes its independent cover and complete 18-page English sequence, published at the artist’s November 16, 2026 request. All 19 selected images match the current production hashes, including the latest page 1 revision and current-number-only page footers. It appears after Chapter 2 and before Chapter 9. Original artwork post links remain pending. Existing chapter covers, edition links, and progress compatibility are preserved.

Draconia Chapter 6, The Slap, includes its approved independent cover and all 61 formal English pages. Every source hash matches the current formal production record, including the recent narration revisions and November 16 paper-and-quill revision to page 44. Original artwork post links remain pending. Published at the artist’s November 17, 2026 request.

Flirt Chapter 20 includes its independent cover and complete 24-page English sequence, published at the artist’s November 17, 2026 request. All selected source hashes match the current production records, including the latest page 6 scale revision, page 22 hand repair, and page 24 ending. Pages extended for narration retain their full height at 1024 pixels wide. Original artwork post links remain pending. Chapter 2’s approved cover and edition 3 compatibility, along with Draconia’s Chapter 5.3 Not Adapted notice, are preserved.

Flirt Chapter 4 includes its independent cover and complete 25-page English sequence, published at the artist’s November 17, 2026 request. All 26 selected images match the current production hashes, including the latest page 16 revision. It appears after Chapter 3 and before Chapter 9. Original artwork post links remain pending. All prior chapters, the original-ratio reading and zoom styles, and Draconia’s Not Adapted list are preserved.

American Vacation Chapter 2 is complete on the website, with its existing cover and all 42 formal English comic pages. Pages 29–42 were added at the artist’s December 17, 2026 request, including the latest approved page 32 spatial revision and page 36 layout. Pages 25–28 now use their formal source paths; their artwork and published page identities are unchanged. All 18 formal page hashes match their current save records. Collection and reading pages no longer describe Chapter 2 as in progress. Original artwork X links remain pending; no novel text is hosted.

Flirt Chapter 5 includes its independent cover and complete 17-page English sequence, published at the artist’s November 18, 2026 request. All 18 selected images match the current production hashes, including the latest page 1 title removal and pages 12 and 14 hand revisions. It appears after Chapter 4 and before Chapter 9. Original artwork post links remain pending. All prior chapters and features are preserved.

Draconia Chapter 6.1, Chocolate, includes its approved independent cover and all 40 formal English pages, published at the artist’s November 19, 2026 request. All 41 source hashes match current formal production records, including the latest narration placement and typography, pages 34–35 color matching, and the artist-selected page 36. Original artwork post links remain pending. All earlier chapters, other comics, per-page revisions, and the Not Adapted section are preserved.

Flirt Chapter 6 includes its independent cover and complete 24-page English sequence, published at the artist’s November 19, 2026 request. All 25 selected images match the current production hashes, including the latest page 3 speech-bubble repair and pages 19–20 hand revisions. It appears after Chapter 5 and before Chapter 9. Original artwork post links remain pending. All prior chapters and features are preserved.

Draconia Chapter 6.2, Found on the Path, includes its approved cover and all 24 formal English pages. All 25 source hashes match current formal production records, including the latest approved pages 5, 23, and 24. Original artwork post links remain pending. Earlier chapters, other comics, page revisions, and the Not Adapted section are preserved.

Flirt Chapter 7 includes its independent cover and complete 20-page English sequence, published at the artist’s November 20, 2026 request. All 21 selected images match current production hashes, including the latest page 18 redraw. It appears after Chapter 6 and before Chapter 9. Original artwork post links remain pending. All prior chapters and features are preserved.

Optional artist support links point to https://ko-fi.com/wanruochenhun. Home and comic headers, collection and chapter-list support panels, and the prominent artist buttons provide access. Every chapter ends with the approved warm support card before chapter comments; page mode shows it on the final available page and scroll mode places it after all chapter images. Support helps cover AI art tool subscriptions. No payment forms or third-party donation scripts are embedded.

Short Comics: six comics (67 colour English pages) sourced from Focolate @ bilibili, with English translation and colouring by Crepuscule3307. Every short links to its original video. English display titles describe the stories; no new cover artwork was created. The original page numbering is preserved, including the source video that skips printed page 10. The three earlier collections and all of their pages remain unchanged.

Per-page anonymous comments use compact speech-bubble buttons: a plus sign for empty pages and the comment count otherwise. Desktop buttons sit beside the artwork; narrow screens place them below the image without covering art or source links. Counts load near the viewport and reuse their response when opened. Existing page identities and comments are preserved.

On desktop viewports at least 1100px wide, opening a page comment bubble reserves a separate right-hand column for that page’s comments. The column stays in view while reading its image, scrolls independently, and has a close button. Narrower screens retain the below-image panel. Comment data and page keys are unchanged.

Draconia Chapter 7, The Ferret, includes its approved cover, story pages 1–60 and back cover 61. All 62 images match the November 25 formal SHA manifest and individual approval records, including the latest pages 44–45. Original artwork X links are pending; the original story directory remains linked. Source images and production records are unchanged.

Flirt Chapter 21 includes the current independent cover and complete 26-page English sequence, including the latest page 12 revision. All 27 reading images match the current production SHA records. Publication is authorized by the artist’s November 28 request; local production review records and source PNGs remain unchanged. Original artwork X links remain pending.

Chapter cards in all collections omit their former original-chapter/source links and their reserved space, making chapter rows more compact while preserving horizontal gaps and cover sizes.

Draconia’s chapter-list heading shows the chapter count without the outdated Years One & Two setting label or its separator. Other collections retain their setting labels.

Draconia Chapter 7.1, Bounce, includes the approved cover and all 46 numbered English pages. All 47 source images match the current formal production SHA records, including the latest approved page 31 revision. Original artwork X links remain pending. Source artwork and production records are unchanged.

Flirt Chapter 22 includes the current three-character cover and complete 22-page English sequence, including the latest page 1, 2, 9 and 14 revisions. All 23 source images match the current production SHA records. Publication is authorized by the artist’s December 1 request; production records and source PNGs remain unchanged.

X, Instagram and Ko-fi are prominent buttons near the top of home and comic collection pages. The same three actions appear in the existing warm support card at each chapter end. Instagram points to https://www.instagram.com/crepuscule3307/. Social links open in a separate tab with opener protections.

Draconia Chapter 7.2, Mostly, includes the approved English cover and all 35 numbered pages. All 36 source images match their latest formal approval SHA records, including the December 2 revisions to pages 16 and 25. Original artwork X links remain pending. Source artwork, production records, and Chinese editions are unchanged.

Flirt Chapter 23 includes the current English cover and all 26 numbered pages, matching the current production index. Publication is authorized by the artist’s request; source PNGs and local review records are unchanged. The top-right Support my art link has been removed from the collection, comic and reader headers.

Flirt Chapter 24 includes the current English cover and all 33 numbered pages, matching the current production index. Publication is authorized by the artist’s request; source PNGs and local review records are unchanged. Original artwork X links remain pending.

Draconia’s 1,000-page celebration insert appears in Chapter 8 after numbered page 6 (994 existing numbered pages + 6). Its exact PNG master is retained outside site/. The source catalog chapterInserts entry selects this artwork; the exporter puts it in chapter.inserts and preserves its aspect ratio. Inserts never contribute to pageCount, totalPages or totalImages. The reader displays the poster between pages 6 and 7 with its own label and stable insert URL, preserving numbered-page URLs, reading progress and comments. The celebration artwork is excluded from page and reading-image totals; the QA fixture is not published. Release details: qa/draconia-1000-milestone/publication-plan.json.

Draconia Chapter 8, Ask Properly, includes the approved cover and 81 comic images: the original numbered 1–78 sequence with page 53 replaced by 53A/53B, and the two approved continuation pages between 64 and 65. Each image matches its current formal audit SHA; source PNGs and production-review records are unchanged. The 1,000-page celebration poster follows page 6 as a separate uncounted insert. Original artwork X links remain pending.

Flirt Chapter 25 includes its approved English cover and all 27 formal numbered pages. All 28 source PNG hashes match the current formal production index, including the December 5 redraws and winter-scene revisions. Original artwork X links remain pending. Other chapters, Draconia’s uncounted celebration insert, existing engagement features and media hosting settings are preserved.

Flirt Chapter 26 includes its approved English cover and all 22 formal numbered pages. All 23 source PNG hashes match the current formal production index. Original artwork X links remain pending. Existing chapters, Draconia’s continuous Chapter 8 page labels and revised uncounted celebration poster, Not Adapted entries, engagement features and image hosting settings remain unchanged.

Draconia Chapter 9, The Yule Ball, includes the current approved cover and 87 formal comic pages in the formal reading order. Four approved continuation pages after source pages 55, 58, 73 and 76 are included; the website labels every numbered page continuously from 1 to 87. All 88 source PNG hashes match their formal audit records. Pending production revisions are excluded. Original artwork X links remain pending. Earlier chapters, uncounted celebration artwork, Not Adapted entries, comments and likes remain unchanged.

The approved Chapter 9 dance revision replaces page 55 and adds the dance continuation as page 56. The previous page 56 and later pages move forward by one, so the chapter has 88 numbered pages plus the cover. Edition 2 reader links and the page selector use the new numbers. Earlier links, saved reading positions, and existing page comments still refer to their original artwork.

Draconia Chapter 9.2, Three Days, includes its approved cover and 50 formal English comic pages. Flirt Chapter 27 includes its approved cover and 34 formal English comic pages. All 86 source PNGs match the current formal approval records. Pending production revisions are excluded, and source artwork and production records are unchanged. Website page numbers are continuous natural numbers. Original artwork X links remain pending. All prior chapters, including the latest Chapter 9 dance continuation and page/comment mapping, Not Adapted notices, engagement features and media routing are preserved. Published at the artist’s December 15, 2026 request.

Flirt Chapter 28 includes the current English cover and all 19 approved numbered pages. All 20 source PNG hashes match the current production index. The artist’s Chapter 28 upload request authorizes publishing the existing cover without changing its local review flags. Earlier chapters, continuous page numbering, comments, likes and media routing are preserved. Original artwork X links remain pending. Published at the artist’s December 16, 2026 request.

Draconia Chapter 10, The Losing Side, includes its approved cover and 68 formal English comic pages. Flirt Chapter 29 includes its approved cover and all 29 formal numbered pages. All 99 source PNGs match their formal approval records; pending production revisions and unapproved inserts are excluded. Website page labels are continuous natural numbers. Source artwork, production records, all previous chapters, Not Adapted entries, engagement features and media routing remain unchanged. Original artwork X links remain pending. Published at the artist’s December 18, 2026 request.

Draconia Chapter 10.1, The Thing He’d Miss, includes its approved cover and all 28 formal English comic pages. Flirt Chapter 30 includes its approved cover and all 20 formal numbered pages. All 50 source PNGs match their current formal approval records. Pending production revisions are excluded. Earlier chapters, source artwork, production records, Not Adapted entries, engagement features and media routing remain unchanged. Original artwork X links remain pending. Published at the artist’s December 18, 2026 request.

Draconia Chapter 10.1b, The Cupboard, includes its approved cover and all 16 formal English comic pages, numbered consecutively. The current formal source PNGs match their approval records; pending page 2 production revisions are excluded. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending. Published at the artist’s December 20, 2026 request.

Flirt Chapter 31 includes the latest cover and all 30 numbered English comic pages, published at the artist’s December 20, 2026 request. All 31 source PNGs match the current production manifest. The source files retain their existing pending filenames and production state; this release does not rename or formally save artwork. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Harry Potter and the American Vacation Chapter Three includes the latest cover and all 55 numbered English comic pages, published at the artist’s December 20, 2026 request. All 56 source PNGs match the current chapter manifest. Chapters 1–3 are now available in full; the series remains open for further chapters. Source artwork and production state are preserved. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Draconia Chapter 10.1c, Green Thread, includes its latest approved cover and all 31 formal English comic pages, including the closing back-cover page. All 32 source PNGs match their formal records. Numbering runs consecutively from 1 through 31. Original artwork X links remain pending. Published at the artist’s December 21, 2026 request.

Flirt Chapter 32 includes the latest cover and all 33 numbered English comic pages, published at the artist’s December 21, 2026 request. All 34 source PNGs match the current production manifest. Pages 18–20 use their confirmed files; the remaining pages retain their pending filenames and production state. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Flirt Chapter 33 includes its latest cover and all 19 numbered English comic pages. Draconia Chapter 10.1d, Plain Brown Paper, includes its approved cover and all 24 formal numbered pages. All 45 source PNGs match their production records; Flirt source filenames and production status are preserved. Numbering is consecutive within each chapter. Original artwork X links remain pending. Published at the artist’s December 21, 2026 request.

Flirt Chapter 34 includes its approved cover and all 28 numbered English comic pages, published at the artist’s December 23, 2026 request. All 29 source PNGs match the current production manifest, including the latest page 16–28 revisions. Source filenames and production status are preserved. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Flirt Chapter 12 uses the existing original cover and all 20 pages from the new whole-page edition dated December 20, 2026, as explicitly requested by the artist on December 23, 2026. All 21 source PNGs match their production manifests. The chapter is inserted between Chapters 11 and 13; numbering is consecutive, and previous chapters and engagement data are preserved. Original artwork X links remain pending.

Draconia Chapter 10.1e, Something That Fights Back, includes its latest formal cover and all 37 numbered English comic pages, including the closing back-cover page. All 38 source PNGs match their formal records. The chapter uses approved formal artwork; pending revisions retain their production status. Numbering runs consecutively from 1 through 37. Original artwork X links remain pending. Published at the artist’s December 23, 2026 request.

Draconia Chapter 10.2, The Toast, includes its latest approved cover and all 26 formal numbered English comic pages, including the closing page. All 27 source PNGs match their current formal records. Numbering runs consecutively from 1 through 26. Previous chapters and engagement data are preserved. Original artwork X links remain pending. Published at the artist’s December 24, 2026 request.

Flirt Chapter 35 includes its approved cover and all 43 numbered English comic pages, published at the artist’s December 24, 2026 request. All 44 source PNGs match the current production manifest and its natural reading order. Pages 31–33 use their confirmed files; source filenames and production status are preserved. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Flirt Chapter 36 includes its latest cover and all 30 numbered English comic pages, published at the artist’s December 25, 2026 request. All 31 source PNGs match the current production manifest. Source filenames and production status are preserved. Numbering is consecutive. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Draconia Chapter 10.3, Yes, Father, includes its latest approved cover and all 32 formal numbered English comic pages, including the closing page. All 33 source PNGs match their current formal records. Numbering runs consecutively from 1 through 32. Previous chapters and engagement data are preserved. Original artwork X links remain pending. Published at the artist’s December 27, 2026 request.

Flirt Chapter 37 includes its latest cover and all 46 numbered English comic pages, published at the artist’s December 29, 2026 request. All 47 source PNGs match the current production manifest. Source filenames and production status are preserved. Numbering is consecutive. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Flirt Chapter 38 includes its latest cover and all 26 numbered English comic pages, published at the artist’s December 30, 2026 request. All 27 source PNGs match the current production manifest. Source filenames and production status are preserved. Numbering is consecutive. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Flirt Chapter 39 includes its latest cover and all 41 numbered English comic pages, published at the artist’s December 31, 2026 request. All 42 source PNGs match the current production manifest. Source filenames and production status are preserved. Numbering is consecutive. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Flirt Chapter 40 includes its latest cover and all 31 numbered English comic pages, published at the artist’s December 31, 2026 request. All 33 source PNGs match the current production manifest. The supplied 1,000-page celebration poster is inserted after page 9 and before page 10, with a separate stable comment key. The poster is excluded from chapter, comic and website page/image totals. Source filenames and production status are preserved. Numbering is consecutive. Previous chapters, engagement data and media routing remain unchanged. Original artwork X links remain pending.

Draconia Chapter 10.1f, Fair Play, includes its latest approved cover and all 122 formal numbered English comic pages, including the closing back-cover page. All 123 source PNGs match their current formal records. Numbering runs consecutively from 1 through 122. Previous chapters and engagement data are preserved. Chapter 10.1f is inserted after 10.1e and before 10.2; the latest chapter remains 10.3. Original artwork X links remain pending. Published at the artist’s December 31, 2026 request.

The artist’s reading-order correction places Draconia Chapter 10.1f after Chapter 10.3. The chapter list, reader navigation and latest listed chapter follow this order. Comic assets, page numbers, totals and engagement identifiers remain unchanged.
