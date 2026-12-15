# solana: DATA (research dump; every number carries a source)
_Read dates are YYYY-MM-DD. [VERIFY] = live-drift, re-pull before recording/render._
_Compiled 2026-12-13 for the LOCKED brief "Smart Money Is Going All In on Solana" (working title; about 4:15 delivered, never over 4:30; both headline deals are ANNOUNCED PLANS, not live products; no price target). Spelling per persona. No em dashes._

**Source access notes (read before citing):**
- **DTCC primary, opened in full:** the 2026-11-12 release https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana and the 2026-10-28 go-live release https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-goes-live (both saved as `research/page-dtcc-*.html`). The one-page "Scope at Launch and What's Next" PDF (https://communications.dtcc.com/rs/669-QIL-921/images/DTCC%20Tokenization%20Service%20At-a-Glance.pdf?version=1) was read as a PDF; its file metadata is dated 2026-10-16, so it PREDATES the Solana news and does not list Solana.
- **Zelle: there is NO Zelle / Early Warning press release naming Solana.** Checked 2026-12-13: https://www.earlywarning.com/press-releases (newest item 2026-10-08, nothing in November or December), https://www.zelle.com/newsroom (newest release 2026-09-29), a domain-restricted search of zelle.com, earlywarning.com, anchorage.com, prnewswire.com, businesswire.com. The primary sources for the Solana news are (a) Zelle's own executive on stage, on video: "Breakpoint 2026: Zelle Goes Global", Solana's YouTube channel, https://www.youtube.com/watch?v=-1Hi3KdfY28 (8:05, uploaded 2026-11-19), and (b) the Solana Foundation recap https://solana.com/news/day-1-at-breakpoint-2026-mainnet-1-0-zelle-and-londons-crypto-moment (2026-11-18).
- **solana.com rate-limits hard (HTTP 429)** to WebFetch and to repeated curl. Five pages were saved with a browser user agent and read from disk (`research/page-solana-*.html`): the DTCC post, the Breakpoint Day 1 recap, the Solana 1.0 post, the Alpenglow upgrade page, the branding page. The standard telemetry paths on solana.com (`/stats` `/v1/stats` `/api/stats` `/metrics` `/status` `/status.json` `/health` `/v1/health` `/facts` `/facts.json` `/.well-known/` `/version.json` `/changelog` `/changelog.json` `/llms.txt` `/llms-full.txt` `/openapi.json` `/sitemap.xml` `/robots.txt`) ALL returned 429 at 14:35 UTC: that is the rate limit, not a verdict on whether they exist. Live network numbers were read instead from the public mainnet RPC, status.solana.com and DefiLlama (raw JSON in `research/`).
- **X (x.com) not opened** (login wall). Two Solana posts surfaced as search snippets only (https://x.com/solana/status/2122625793641816300 and https://x.com/anza_xyz/status/2112905478921736411); nothing in this file rests on them alone.
- **Video quotes:** the Zelle clip words were checked against the AUDIO (two sections pulled and transcribed locally) and against YouTube's own captions. The opening-keynote words (Lily Liu, Rachel Conlan) were read from YouTube's captions only; the audio pull for that video stalled, so those windows must be re-heard at capture.
- **403 / not opened:** globenewswire.com (Forward Industries release; read through the Finviz repost of the same release), eatonvance.com (Morgan Stanley release; The Block's report used instead).
- **Raw evidence** (JSON, saved pages, caption files): `video-creation/longform-edited/media/solana/research/`.

---

## 1. The thesis, sourced

Each row: statement · source URL · read date · confidence.

| # | Claim (as the brief states it) | Source (opened) | Read | Confidence |
|---|---|---|---|---|
| T1 | DTCC said it plans to connect its Tokenization Service to Solana. Verbatim: DTCC "today announced plans to enable the tokenization of eligible The Depository Trust Company (DTC)-custodied assets on Solana." Sub-headline: "DTC-tokenized assets expected to be available on Solana in the second half of 2027." | https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana (dated Nov 12, 2026) | 2026-12-13 | HIGH (primary, verbatim) |
| T2 | DTCC is the plumbing of the US securities market. Verbatim boilerplate: "In 2025, DTCC's subsidiaries processed securities transactions valued at U.S. $4.7 quadrillion and its depository subsidiary provided custody and asset servicing for securities issues from over 150 countries and territories valued at U.S. $114 trillion." | same release, "ABOUT DTCC" | 2026-12-13 | HIGH (primary, verbatim) |
| T3 | Zelle said on stage at Breakpoint 2026 (London, Day 1, 2026-11-16) that it is building ZelleUSD on Solana. Verbatim from the audio, Alexandra Lang of Zelle: "And so we're here today to talk about our partnership with Solana. Solana is a partner we chose because we're here to deliver payments at scale." | https://www.youtube.com/watch?v=-1Hi3KdfY28 (about 4:22 to 4:33) | 2026-12-13 | HIGH (primary, on video, audio checked) |
| T4 | Solana Foundation's own account of the same session: "Zelle completed its first live confidential transfer on Solana, sending $1.25 million in ZelleUSD (ZLUSD) on stage, and confirmed ZelleUSD will launch on Solana for international payments." And: "It is now building ZelleUSD, a dollar-backed stablecoin developed with Anchorage Digital, on Solana and will work with Solana developers to test confidential transfers and balances." | https://solana.com/news/day-1-at-breakpoint-2026-mainnet-1-0-zelle-and-londons-crypto-moment (dated November 18, 2026) | 2026-12-13 | HIGH for "building / will launch"; the $1.25 million figure is Solana Foundation's, not heard in the stage audio (see Do-not-air) |
| T5 | Zelle is the payments network owned by the big US banks. Verbatim: "Early Warning is owned by seven of the nation's leading financial institutions including Bank of America, Capital One, JPMorgan Chase, PNC Bank, Truist, U.S. Bank, and Wells Fargo." 2025: "$1.2+ trillion in payments, up 20% year over year", "4.2 billion total transactions", "A record 100 million bank and credit union accounts used Zelle in December". | https://www.earlywarning.com/press-release/zelle-heads-india-unveils-zelleusd-stablecoin-other-markets (June 11, 2026) and https://www.earlywarning.com/press-release/zelle-posts-20-growth-12-trillion-sent-far-outpacing-consumer-spending-and-cementing (February 11, 2026) | 2026-12-13 | HIGH (primary, verbatim) |
| T6 | "Both picked Solana within the same week." The DTCC release is dated Thursday 2026-11-12; the Zelle session was Monday 2026-11-16. That is 4 days apart (my calc), but in two different calendar weeks. | T1 and T4 sources | 2026-12-13 | MEDIUM: true as "four days apart" or "within five days"; loose as "the same week" (Open question 2) |
| T7 | "They are not talking about Solana any more, they are building on it." Supported in the sources' own words: DTCC "plans to enable" and "is planned for the second half of 2027"; Zelle "is now building ZelleUSD ... on Solana" and "to test out new privacy features". Neither is live. | T1, T3, T4 sources | 2026-12-13 | HIGH for "announced / is building / is planned"; ZERO support for "is live" |
| T8 | "Smart money is putting its chips down." Supported as institutions BUILDING and LISTING products (section 2, pillar 3). NOT supported as money flowing into SOL right now: SOL is down 31.0% since the DTCC news (my calc, $83.24 on 2026-11-12 to $57.45 on 2026-12-13, CoinGecko), and US spot SOL ETF flows were flat to negative across late November and December (Farside table). | https://api.coingecko.com/api/v3/coins/solana , https://farside.co.uk/sol/ | 2026-12-13 | MEDIUM (see Open question 1; the angle survives as "building before the products go live") |
| T9 | "Set to explode in the coming years." No source can support a forecast. It airs only as Mike's first-person conviction. The dated things that ARE sourced: Stellar connects to DTCC's service in the first half of 2027 (per coverage of DTCC's May 27 release), Solana in the second half of 2027 (DTCC primary). | T1 source; https://finance.yahoo.com/markets/crypto/articles/solana-becomes-fifth-network-dtcc-235700743.html | 2026-12-13 | OPINION (Mike's), dates HIGH |

---

## 2. Pillar facts

### Pillar 1: DTCC picks Solana

- **What DTCC is, one line a viewer gets:** the company behind clearing, settlement and custody for US securities. Its own words: "the premier post-trade market infrastructure for the global financial services industry." (https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana, read 2026-12-13).
- **Scale (2025, primary):** $4.7 quadrillion of securities transactions processed by DTCC's subsidiaries; $114 trillion of securities in custody at its depository (DTC), from over 150 countries and territories; over 50 years of experience; 19 locations (same release, "ABOUT DTCC", read 2026-12-13). The go-live release says: "Today, DTC has more than $114 trillion in assets under custody." (https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-goes-live, read 2026-12-13).
- **What was announced on 2026-11-12 (primary, verbatim):** "DTS launched on Oct. 28. The integration with Solana, which is expected to support rapid conversion of eligible traditional assets into tokenized form and related token lifecycle functionality, is planned for the second half of 2027." (DTCC release, read 2026-12-13).
- **The quotes (primary, verbatim, DTCC release 2026-11-12):**
  - Frank La Salla, President and Chief Executive Officer of DTCC: "DTCC is bringing regulated, DTC-tokenized securities to another major blockchain ecosystem, giving market participants greater choice in where they access and utilize tokenized assets while preserving the protections of traditional markets and expanding opportunities for liquidity, collateral mobility and capital efficiency."
  - Brian Steele, Managing Director, President of DTCC Clearing & Securities Services: "DTC-tokenized assets made available on Solana, and all blockchain networks integrated with the service, will retain the same investor protections, ownership rights and regulatory safeguards that apply to traditionally held securities." (the release sets "and all blockchain networks integrated with the service" off with dashes; commas used here per the no-em-dash rule)
  - Nadine Chakar, Managing Director, Global Head of DTCC Digital Assets: "DTCC is committed to providing an open and connected platform that provides our users with access to mature distributed ledger technology networks like Solana that have established performance, security and governance features."
  - Nick Ducoff, GM, Institutional, Solana Foundation: "Institutions choose Solana because it already runs real financial activity at scale. Bringing the DTCC Tokenization Service to Solana connects one of the most trusted names in post-trade infrastructure with a network built for always-on markets, enabling tokenized securities to settle and move as easily as any other asset on-chain."
- **What the Tokenization Service (DTS) is (primary, go-live release 2026-10-28):** "DTS enables the minting of tokenized representations of real-world assets held at DTC." Tokenized securities "retain the ownership rights, investor protections and economic entitlements of their traditional counterparts." It "is currently integrated with the Canton Network and DTCC's private Besu network, with additional blockchain networks to be added in 2027."
- **Who can use it / hold the tokens (primary):** DTC Participants and wallets registered with DTC. "To date, 20 DTC Participants (clients) have signed agreements to access DTS including Alpaca, Apex Clearing Corporation, Barclays, Bank of America, BNP Paribas, Brown Brothers Harriman, Citadel Securities, Citi, Clear Street, DriveWealth, Edward Jones, Fidelity Investments, Interchange Clearing, J.P. Morgan, Marex, Mirae Asset Securities (USA) Inc., Morgan Stanley, State Street, UBS and Velocity Capital LLC. Future users will be onboarded on a rolling basis." (go-live release). The overview PDF: "24/7 intra-chain, peer-to-peer transfers between DTC-registered wallets" and "Compliance-enabled tokens with transfer restrictions" and "Official books and records remain with DTC" (PDF, read 2026-12-13). So this is not open retail trading of stocks on Solana; it is tokens moving between registered institutional wallets.
- **What can be tokenized (primary):** "In December 2025, DTC received a No-Action Letter from the U.S. Securities and Exchange Commission authorizing it to tokenize Russell 1000 constituents, exchange-traded funds tracking major indices, and U.S. Treasury securities." (go-live release). The overview PDF shows "~$30T assets available to be tokenized" and "1:1 backed by securities held at DTC". Number of securities at launch: the PDF (file dated 2026-10-16) says 25; the live page https://www.dtcc.com/digital-assets/tokenization says 34 (read 2026-12-13). CONFLICT, see section 4. Which securities will be available on Solana is NOT stated in the Solana release ("eligible ... assets").
- **The network list, and Solana's place in it:**

| # | Network | Status | Source (read 2026-12-13) |
|---|---|---|---|
| 1 | Canton Network | LIVE since 2026-10-28 | DTCC go-live release; PDF "Live at Launch" |
| 2 | Besu (DTCC's private network) | LIVE since 2026-10-28 | DTCC go-live release; PDF "Live at Launch" |
| 3 | Stellar | Anticipated 2027 (first half of 2027 per coverage of DTCC's 2026-05-27 release) | PDF "Anticipated in 2027"; https://finance.yahoo.com/markets/crypto/articles/solana-becomes-fifth-network-dtcc-235700743.html (Unchained, 2026-11-12). The May 27 DTCC release itself was found, not opened: [VERIFY] the "first half" wording at https://www.dtcc.com/news/2026/may/27/tokenization-service-to-connect-with-stellar-public-blockchain-as-dtc-advances-multi-chain-strategy |
| 4 | Arc (Circle) | Anticipated 2027 | PDF "Anticipated in 2027" |
| 5 | **Solana** | PLANNED, second half of 2027 | DTCC release 2026-11-12 |

  Unchained (via Yahoo) counts Solana as "the fifth network" DTCC has named. The PDF also says "+ Additional L1s and L2s aligned with client and market demand" and "The roadmap is indicative and subject to change."
- **Why Solana, in the sources' words:** DTCC calls Solana "a high-performance blockchain network that enables fast and secure digital transactions" and (Chakar) a mature network with "established performance, security and governance features" (DTCC release). Solana Foundation's post adds: "Its sub-second finality and low fees let tokenized securities settle and move as easily as any other asset onchain, around the clock." (https://solana.com/news/dtcc-tokenization-service-to-connect-with-solana, dated November 12, 2026, read 2026-12-13).
- **Reputable coverage, to corroborate only:** The Block, James Hunt, 2026-11-12 (https://www.theblock.co/news/business/2026-11-12-dtcc-plans-bring-tokenized-securities-solana-second-half-of-2027-438559); CoinDesk, Krisztian Sandor, 2026-11-12 (https://www.coindesk.com/business/2026/11/12/dtcc-adds-solana-to-wall-street-tokenization-plans-targeting-2027-rollout). CoinDesk adds context worth knowing: the roughly $30 trillion figure "measures eligibility, not assets already onchain", and Solana had about $600 million in tokenized stocks at the time, most of them synthetic tokens without shareholder rights (CoinDesk citing RWA.xyz; secondary, [VERIFY] before airing).
- **Newer DTCC item (not Solana-specific):** 2026-12-07, "DTCC and Broadridge to Enable On-chain Asset Servicing and Governance, Starting with Proxy Voting for DTC-Tokenized Equities" (listed on the DTCC release page under "Explore Other Press Releases", read 2026-12-13; the release itself not opened).
- **Plain-language summary the sources support (for the strategist, not a quote):** DTCC holds $114 trillion of securities for Wall Street. On 2026-10-28 it switched on a service that turns a slice of those holdings into tokens, first on Canton and on its own private chain. On 2026-11-12 it said Solana is on the list, planned for the second half of 2027. Twenty of the largest banks and brokers are signed up for the service. The tokens move between registered institutional wallets, with the same legal protections as the normal shares.

### Pillar 2: Zelle picks Solana

- **What Zelle is (primary):** the US bank-to-bank payments network run by Early Warning Services, LLC, which "is owned by seven of the nation's leading financial institutions including Bank of America, Capital One, JPMorgan Chase, PNC Bank, Truist, U.S. Bank, and Wells Fargo." (https://www.earlywarning.com/press-release/zelle-heads-india-unveils-zelleusd-stablecoin-other-markets, June 11, 2026, read 2026-12-13).
- **Zelle's size (primary, 2025 full year):** "$1.2+ trillion in payments, up 20% year over year"; "4.2 billion total transactions, a 16% increase"; "An average of $3.4 billion moved every day"; "A record 100 million bank and credit union accounts used Zelle in December"; more than $9 billion in a single day in August 2025; 7.7 million enrolled small businesses (https://www.earlywarning.com/press-release/zelle-posts-20-growth-12-trillion-sent-far-outpacing-consumer-spending-and-cementing, February 11, 2026, read 2026-12-13). Reach: "over 2,400 banks and credit unions" (Lang on stage, 2026-11-16, video 1:18 to 1:27; the February release said "more than 2,300 financial institutions").
- **The stablecoin, first unveiled 2026-06-11 (primary):** "the company unveiled ZelleUSD (ZLUSD), its proprietary U.S. dollar-backed stablecoin. ZLUSD will support future international payment capabilities in other markets ... Further details will be announced in the coming months." The June release names NO blockchain. (Early Warning release June 11, 2026, read 2026-12-13.)
- **The issuer (primary):** ZLUSD is "issued for Zelle® by Anchorage Digital Bank, N.A." and is "redeemable 1:1 for U.S. Dollars"; monthly reserve reports from a "Big Four independent third-party accounting firm" are listed for July, August, September and October 2026 (https://www.anchorage.com/platform/zlusd-reserve-attestations, read 2026-12-13). The page names no blockchain and gives no supply figure.
- **What was said on 2026-11-16 at Breakpoint 2026, Olympia London (primary, the stage video https://www.youtube.com/watch?v=-1Hi3KdfY28, words checked against the audio, read 2026-12-13).** Speaker: Alexandra Lang ("I'm Alex Lang. I'm here representing Zelle and leading our charge to bring consumer payments on chain."). Solana Foundation's recap gives her title as "Zelle VP of Digital Asset Partnerships and Strategy".
  - The problem: "Because sending money around the world is a pain. It's complex, it's fragmented, and it's often unfamiliar. Over half of the remittance services that are offered today don't deliver money as fast as we'd like them to."
  - The stablecoin: "We are thrilled to introduce Zelle USD to the participating institutions in the Zelle network. Zelle USD is a dollar backed stablecoin developed in partnership with Anchorage Digital that is built for payments, to move across borders, and for conversions."
  - Why Solana, in Zelle's own words: "And so we're here today to talk about our partnership with Solana. Solana is a partner we chose because we're here to deliver payments at scale. And Solana presents the features and the growing stablecoin ecosystem that gives us a great place to build."
  - The private transfers, with compliance access: "In developing Zelle USD on a public blockchain, our goal is to protect consumers' sensitive payment information. At the same time, preserving the checks that banks need to monitor and identify suspicious activity. So we're partnering closely with Solana to test out new privacy features that support fraud prevention, legal obligations, and appropriate regulatory oversight."
  - The demo, framed by Zelle as TESTING: "So today I'm excited to give a brief look into some of the testing that we are doing with confidential transfers and confidential balances with Zelle USD on Solana." The demo walked through "three transactions, public and confidential": "a $5 million Zelle USD balance that has been minted and will be sent to Bank Alpha"; Bank Alpha treats a portion as confidential, "now visible to the Zelle network operator and the bank themselves"; an "encrypted transfer where the amount is hidden from the public chain" between Bank Alpha and Bank Beta.
  - The forward-looking line: "we believe at Zelle that the future of consumer payments on a high performance public blockchain is going to look a little something like this".
  - Captions note: YouTube's captions mishear "Zelle" as "Zebu" in several lines of this passage; the audio says Zelle.
- **Solana Foundation's recap of the session (primary for Solana's side):** "Owned by seven of the largest US banks and with more than 2,400 banks and credit unions, Zelle processed over $1 trillion in payments last year. It is now building ZelleUSD, a dollar-backed stablecoin developed with Anchorage Digital, on Solana and will work with Solana developers to test confidential transfers and balances. The goal is to protect customers' sensitive payment data while keeping the fraud and compliance checks banks need to work with institutions around the world." (https://solana.com/news/day-1-at-breakpoint-2026-mainnet-1-0-zelle-and-londons-crypto-moment, read 2026-12-13).
- **Devnet or mainnet:** the stage audio and the Solana recap do not say. Crypto Briefing (Kaye Quema, 2026-11-16) reports the demo ran on "Solana's devnet/testnet, not mainnet" using the Token-2022 confidential transfer extension (https://cryptobriefing.com/zelle-confidential-transfer-solana-zelleusd/, read 2026-12-13). Secondary only: say "a test" or "a demo", which Zelle's own words support; "devnet" is [VERIFY].
- **Launch plan:** NO launch date for ZelleUSD on Solana in any source. Cointelegraph (Isabelle Castro, 2026-11-16, updated 2026-11-23): Zelle gave no launch date for international payments at the event (https://cointelegraph.com/news/zelle-solana-zelleusd-stablecoin-international-payments, read 2026-12-13). Solana Compass (2026-11-16) found no published Solana mint address for ZelleUSD (https://solanacompass.com/news/zelle-picks-solana-for-zelleusd-stablecoin-shows-125m-confidential-transfer-at-breakpoint, read 2026-12-13).
- **The first corridor is India, and it is a SEPARATE thing from ZelleUSD in the primary source:** "India will be the first country where U.S. consumers can use Zelle to send money to family and friends overseas ... Initial availability is expected before the end of this year." The same release says ZLUSD "will support future international payment capabilities in other markets" (Early Warning release June 11, 2026). No source says the India corridor runs on ZelleUSD or on Solana, and no source found reports India live as of 2026-12-13 (search 2026-12-13; nothing newer on the Early Warning or Zelle newsrooms).
- **Cointelegraph's correction note, important:** its 2026-11-23 update "removed quotes from Denise Leonhard, Zelle general manager, at the Solana Foundation's request", saying the video with her comments "hadn't been approved for publication" (read 2026-12-13). Her withdrawn lines still circulate in other write-ups. Do not air them (section 4).
- **Same issuer, same chain, already live (context):** Western Union launched USDPT on Solana on 2026-05-04, issued by Anchorage Digital Bank N.A. (https://ir.westernunion.com/news/archived-press-releases/press-release-details/2026/Western-Union-Launches-USDPT-on-Solana-Advancing-Regulated-Digital-Infrastructure-for-Global-Payments/default.aspx, read 2026-12-13).
- **Plain-language summary the sources support (for the strategist, not a quote):** Zelle moved over $1.2 trillion in 2025 and is owned by seven of the biggest US banks. In June 2026 it unveiled its own dollar stablecoin, ZelleUSD, issued by Anchorage Digital Bank. On 2026-11-16, on Solana's main stage in London, Zelle said Solana is the partner it chose, and showed a test of private transfers where the public cannot see the amount but the bank and the Zelle network operator can. There is no consumer launch date. It is being built and tested.

### Pillar 3: The rest of the smart money (ranked, strongest first)

**A. US spot SOL ETFs (the listed-product proof).**
- First US spot SOL fund with staking: Bitwise Solana Staking ETF (BSOL), began trading on the NYSE 2025-10-28; fee 0.20%. Bitwise's wording: "BSOL is the first ETP in the U.S. to have 100% direct exposure to SOL." (https://bitwiseinvestments.com/newsroom/bitwise-launches-bsol-first-spot-solana-etp-in-us, read 2026-12-13).
- Morgan Stanley Solana Trust (MSOL) launched 2026-07-28, sponsor fee 0.14% (The Block, https://theblock.co/news/markets/2026-07-28-morgan-stanley-debuts-ethereum-solana-etfs-markets-lowest-fee-staking-rewards-409898, read 2026-12-13). On stage 2026-11-16, Rachel Conlan (Solana Foundation): "Morgan Stanley ... launched their own ETF with us in July" (YouTube captions, https://www.youtube.com/watch?v=Hi41dED39O0 about 6:46).
- Flows, the 7 US funds Farside tracks (https://farside.co.uk/sol/, table read 2026-12-13, data through 11 Dec 2026, US$ millions, "Total" row) [VERIFY]:

| Fund | Fee | Cumulative net flow ($M) |
|---|---|---|
| BSOL (Bitwise) | 0.20% | 1,084.0 |
| FSOL | 0.25% | 211.9 |
| GSOL | 0.19% | 118.8 |
| MSOL (Morgan Stanley) | 0.14% | 37.5 |
| VSOL | 0.30% | 19.1 |
| SOEZ | 0.19% | 12.6 |
| TSOL | 0.21% | (100.3) |
| **All 7** | | **1,384** |

  Issuer names for FSOL (Fidelity), GSOL (Grayscale), VSOL (VanEck), SOEZ (Franklin Templeton) and TSOL (21Shares) come from search results, not an opened prospectus: [VERIFY] before putting issuer logos on screen. BSOL and MSOL are confirmed above.
- The honest flow picture: of the last 13 trading days in the table (24 Nov to 11 Dec 2026), 6 had exactly zero net flow, and the days sum to about minus $20 million (my calc from the Farside rows: 0.7, 0.0, (0.9), (6.9), 1.5, 0.0, 0.0, 0.0, 0.0, (12.0), (9.4), 6.8, 0.0). The cumulative $1.384 billion is the airable number; "money is pouring in right now" is not.

**B. Public companies holding SOL (treasury companies).**
- CoinGecko's public-treasury feed: 24 companies hold 18,822,495 SOL, worth $1.08 billion at the read price, 3.17% of circulating supply (https://api.coingecko.com/api/v3/companies/public_treasury/solana, read 2026-12-13 14:17 UTC) [VERIFY].
- Top holders in that feed: Forward Industries (FWDI) 8,727,694 SOL; DeFi Development Corp. (DFDV) 2,600,948; Upexi (UPXI) 2,173,204; Solana Company (HSDT) 2,064,717; Galaxy Digital (GLXY) 760,835 (same feed) [VERIFY].
- Forward Industries, its own release dated 2026-11-10: 8,727,694 SOL "and SOL equivalents" as of 2026-11-09 (includes SOL, fwdSOL and pledged SOL; excludes borrowed SOL), about 1.5% of circulating supply, up 226,396 SOL since 2026-09-30 at an average cost of $75 (release text read via https://finviz.com/news/420510/forward-industries-grows-sol-holdings-to-approximately-87-million-sol-increasing-sol-per-share-to-00824, read 2026-12-13; the GlobeNewswire original returned 403). Same release: net asset value fell from $870.4 million (Sep 30) to $600.3 million (Nov 9). Preliminary, unaudited.

**C. Institutions that built or launched on Solana in 2025 to 2026 (each dated, strongest first).**

| Date | Who | What | Source (read 2026-12-13) |
|---|---|---|---|
| 2026-05-04 | Western Union | Launched USDPT, a US dollar stablecoin on Solana, issued by Anchorage Digital Bank N.A.; the consumer product "Stable by Western Union" slated for 2026 in 40+ countries | Western Union IR release (URL above) |
| 2026-07-28 | Morgan Stanley | Launched the Morgan Stanley Solana Trust (MSOL), fee 0.14% | The Block (URL above) |
| 2026 (June 22 per coverage, [VERIFY]) | Baillie Gifford and BNY | "the UK's first natively tokenised fund on Solana" (Solana Foundation's wording) | solana.com Day 1 recap; launch date from search results only |
| 2026-10-28 | 20 DTC Participants, incl. Bank of America, Citi, J.P. Morgan, Morgan Stanley, State Street, UBS, Fidelity Investments, Citadel Securities | Signed to use DTCC's Tokenization Service (the service Solana joins in the second half of 2027). They signed up for DTS, NOT for Solana specifically | DTCC go-live release |
| 2026-11-16 | MoneyGram and Solflare | Eligible Solflare users can convert USDC to cash at MoneyGram locations in 170 countries and territories | solana.com Day 1 recap |
| 2026-11-16 | Bitso | MXNB, its Mexican peso stablecoin, "is now live on Solana" | solana.com Day 1 recap |
| 2026-11-16 | ICE | "ICE's custody arm featured a new partnership with Abra" | solana.com Day 1 recap |
| 2026-11-12 (lead, NOT opened) | Visa and Anchorage Digital | USDPT reported as a VisaNet settlement asset | search results only (Solana Compass, crypto.news): [VERIFY], do not air without the Anchorage or Visa release |

  One observation, mine, from two primary lists: Bank of America and J.P. Morgan appear BOTH among Zelle's seven owner banks (Early Warning release) AND among the 20 DTC Participants signed to DTS (DTCC release). That is an overlap of names, not a statement that those banks chose Solana.

**D. Stablecoins and real-world assets on Solana (dated, live-drift).**
- Stablecoins on Solana: $13.25 billion on 2026-12-13 (DefiLlama, https://stablecoins.llama.fi/stablecoincharts/Solana, read 2026-12-13 14:16 UTC) [VERIFY]. Same series: $1.83 billion on 2024-01-01, $5.09 billion on 2025-01-01, $16.28 billion on 2025-12-13, $14.25 billion on 2026-01-01. So: 7.2x since the start of 2024 (my calc), but DOWN 18.6% from one year ago (my calc, 13.251 / 16.284).
- Rank by stablecoin supply: 4th, behind Ethereum ($128.86 billion), Tron ($92.12 billion) and BSC ($13.03 billion); Solana $12.88 billion on this endpoint (https://stablecoins.llama.fi/stablecoinchains, read 2026-12-13 14:16 UTC) [VERIFY]. rwa.xyz shows $12.89 billion and 14.19 million stablecoin holders (https://app.rwa.xyz/networks/solana, as of 12/13/2026).
- Stablecoin transfer volume on Solana, last 30 days: $387.19 billion (rwa.xyz, same page) [VERIFY].
- Real-world assets on Solana (excluding stablecoins): $4.44 billion "distributed" value, down 6.84% in 30 days; 1,142,428 RWA holders, up 8.74% in 30 days; 3,620 assets (rwa.xyz, same page, as of 12/13/2026) [VERIFY].
- On stage 2026-11-16, Rachel Conlan said: "Real-world assets hit a record $5 billion. That's up $3 billion since June. And more than a million people hold them." (YouTube captions, https://www.youtube.com/watch?v=Hi41dED39O0 about 6:26 to 6:34). The holder count still matches today; the $5 billion does not (now $4.44 billion).

**Recommended pick for a 4:15 video (research view, the strategist decides):** (1) the cumulative $1.384 billion into US spot SOL ETFs, with Morgan Stanley's own fund; (2) 24 public companies holding 18.8 million SOL; (3) Western Union's dollar stablecoin already live on Solana from the same issuer Zelle uses; (4) over 1.1 million holders of real-world assets on Solana. Each one is a count or a cumulative figure that does not read as wrong on a down day.

### Pillar 4: Everything is being put in place (the network itself)

- **Solana left beta (primary).** "Solana 1.0 marks the network's graduation from 'mainnet beta' to 'mainnet,' retiring the beta designation it has carried since launch." "For users, this is the same network, nothing changes." (https://solana.com/news/solana-1-0-dropping-beta-and-what-comes-next, dated November 16, 2026, read 2026-12-13). Announced on stage by Lily Liu, Solana Foundation President: "So today I want to share that Solana is out of beta." (YouTube captions, https://www.youtube.com/watch?v=Hi41dED39O0 about 3:52). It is a naming and versioning milestone that recognizes the upgrades below; it is not itself a new upgrade.
- **Alpenglow, the new consensus, is LIVE (primary).** "Alpenglow is live on mainnet. It activated in epoch 1064, which started on Wednesday, October 21, 2026, at approximately 13:36 UTC." "Under TowerBFT, that took about 12.8 seconds. Alpenglow targets roughly 150 milliseconds." Genesis block slot 459,652,999, "certified with votes from 446 of the network's 654 validators". (https://solana.com/upgrades/alpenglow, "Updated November 2026", read 2026-12-13). Note the word: 150 milliseconds is the TARGET the page publishes ("~150ms Target finality"); no measured mainnet finality figure was found in a primary source.
- **Two phases; one shipped, one not (primary, same page):** Votor (the voting protocol) "shipped in Agave 4.3 and has been live on mainnet since epoch 1064." Rotor (block propagation) "is planned for a later release now that Votor is live, and is not yet scheduled."
- **Block time halved (primary, same page):** "Block time was cut separately, by reduced slot times, from 400ms to 200ms in four stages that completed in October 2026." Read live: 214.9 ms average slot time over the last 60 minutes (my calc from `getRecentPerformanceSamples`, https://api.mainnet-beta.solana.com, read 2026-12-13 14:16 UTC) [VERIFY].
- **Lily Liu's on-stage summary of what 1.0 recognizes (YouTube captions, about 4:46 to 5:46, 2026-11-16):** "Blocks went from 400 milliseconds to 200 milliseconds"; "Each block can now carry more than three times as much"; "We brought rent down 10 times"; "And we have 150 millisecond finality ... transactions are final in the blink of an eye, down from about 13 seconds." The "three times" and "rent down 10 times" items were NOT cross-checked against a release note: stage claims, attribute them or leave them out.
- **Firedancer, the second validator client (independent codebase).** Solana Foundation: "The deployment of Firedancer, a validator client developed independently from Agave, adds greater diversity to the software running the network." (Solana 1.0 post, read 2026-12-13). On stage at Breakpoint, Michael McGee of Firedancer: "101 staked nodes in 27 cities, 18% of stake right now" and "Alpenglow shipped" and "another thing we shipped, 200 millisecond slot times" ("Firedancer: You Are Here", https://www.youtube.com/watch?v=2JPi-Hl6MXA about 1:10 to 3:00, YouTube captions, uploaded 2026-11-21, read 2026-12-13) [VERIFY, stage figure, drifts]. See the conflict on Firedancer and the Alpenglow migration in section 4.
- **The product's own live numbers (telemetry sweep, read 2026-12-13 14:16 UTC, raw JSON in `research/`):**

| Metric | Value at read | Source |
|---|---|---|
| Network status | "All Systems Operational", no open incidents | https://status.solana.com/api/v2/summary.json |
| Transactions per second, last 60 min | 1,161 (my calc: 60 one-minute samples; vote transactions no longer sit in blocks since Alpenglow, so this is user traffic) | RPC `getRecentPerformanceSamples` |
| Implied daily transactions | about 100 million (my calc, 1,161 x 86,400; an extrapolation from one hour, not a daily count) | same |
| Lifetime transaction count | 571.0 billion (includes years of vote transactions) | RPC `getEpochInfo` |
| Epoch | 1113 | RPC `getEpochInfo` |
| Active validators | 639 voting, 43 delinquent | RPC `getVoteAccounts` |
| Staked SOL | 414.3 million, 64.8% of total supply (my calc) | RPC `getVoteAccounts`, `getSupply` |
| Validators controlling one third of stake | 18 (my calc, largest first) | RPC `getVoteAccounts` |
| Inflation rate | 3.51% a year | RPC `getInflationRate` |
| Fees paid across Solana apps | $7.80 million in 24h; $223.6 million in 30 days; $3.79 billion in 1 year | DefiLlama fees overview, chain Solana, https://api.llama.fi/overview/fees/Solana |
| DEX volume on Solana | $684 million in 24h; $42.8 billion in 30 days (down 55% month over month); $992.6 billion in 1 year | https://api.llama.fi/overview/dexs/Solana |
| DeFi TVL | $4.04 billion, 2nd among chains behind Ethereum ($32.25 billion) | https://api.llama.fi/v2/chains |

  All [VERIFY]. Stage figures from 2026-11-16 that could NOT be reproduced here and should stay attributed or out: "over 2.2 million wallets that are active on Solana every day", "On the peak day, August 21st, the network processed over 217 million real transactions", "In the first quarter, apps on Solana earned $370 million" (Rachel Conlan, YouTube captions, https://www.youtube.com/watch?v=Hi41dED39O0 about 7:32 to 8:22).
- **Resilience, in Solana's own words on stage:** "even in August when 29% of stake dropped out, the blocks kept coming" (Rachel Conlan, same video, about 8:24). Cointelegraph adds: Solana has stayed up since February 2024, and an August 2026 routing failure at Teraswitch took 29% of the network offline with slower finality during the event (Cointelegraph 2026-11-16, secondary).
- **Brand colors for the look (measured off solana.com):** "solana purple #9945FF", "solana green #14F195" (https://solana.com/branding, "Colors", read 2026-12-13).

### Pillar 5: Set to explode in the coming years (the dated timeline)

| Date | Event | Source (read 2026-12-13) |
|---|---|---|
| 2025-10-28 | Bitwise BSOL, the first US spot SOL staking fund, starts trading | Bitwise newsroom |
| 2025-12 | SEC staff No-Action Letter lets DTC tokenize Russell 1000 stocks, major-index ETFs and US Treasuries | DTCC go-live release |
| 2026-05-04 | Western Union launches USDPT on Solana (issuer: Anchorage Digital Bank N.A.) | Western Union IR release |
| 2026-06-11 | Zelle unveils ZelleUSD (ZLUSD) and names India as its first international corridor | Early Warning release |
| 2026-07-28 | Morgan Stanley Solana Trust (MSOL) launches | The Block |
| 2026-10-21 | Alpenglow live on Solana mainnet (finality target about 150 ms, down from about 12.8 s) | solana.com/upgrades/alpenglow |
| 2026-10-28 | DTCC Tokenization Service goes live on Canton and Besu; 20 DTC Participants signed | DTCC go-live release |
| 2026-11-12 | DTCC announces plans to connect the service to Solana | DTCC release |
| 2026-11-16 | Solana 1.0 (out of beta) announced; Zelle says it is building ZelleUSD on Solana and shows a confidential-transfer test | solana.com 1.0 post; Zelle stage video; solana.com Day 1 recap |
| "before the end of this year" (2026) | Zelle's India corridor, initial availability EXPECTED. Not confirmed live as of 2026-12-13; not tied to Solana in any source | Early Warning release June 11, 2026 [VERIFY] |
| 2027 (first half per coverage) | Stellar connects to DTCC's service | Unchained via Yahoo; DTCC PDF says "Anticipated in 2027" [VERIFY] |
| 2027 | Arc (Circle) connects to DTCC's service | DTCC PDF "Anticipated in 2027" |
| **Second half of 2027** | **DTC-tokenized assets expected to be available on Solana** | DTCC release 2026-11-12 |
| No date | ZelleUSD live on Solana for consumers | NOT FOUND (checked: Early Warning newsroom, Zelle newsroom, the stage video, solana.com recap, Cointelegraph, Solana Compass) |
| No date | Rotor, the second phase of Alpenglow | "not yet scheduled" (solana.com/upgrades/alpenglow) |

**Shipped vs planned (one-line ledger for the close):**
- SHIPPED: US spot SOL ETFs (since 2025-10-28; Morgan Stanley's since 2026-07-28); Western Union's USDPT on Solana (2026-05-04); Alpenglow's Votor (2026-10-21); 200 ms block time (October 2026); Solana 1.0 naming (2026-11-16); DTCC's Tokenization Service itself, on Canton and Besu (2026-10-28).
- IN PROGRESS: Zelle "is now building ZelleUSD ... on Solana" and is running "testing ... with confidential transfers and confidential balances" (Solana Foundation's and Zelle's own words).
- PLANNED / RESEARCH: DTCC on Solana, "planned for the second half of 2027"; Zelle's India corridor, "expected before the end of this year"; ZelleUSD consumer launch, no date; Rotor, "not yet scheduled".

### Coin-research dossier: rows not covered above (per `coin-research.md`)

- **Row 2, what it is:** a proof-of-stake layer 1. DTCC's description: "a high-performance blockchain network that enables fast and secure digital transactions" (DTCC release). No contradiction found between Solana's own descriptions in the pages read.
- **Row 3, tokenomics:** no maximum supply; total supply 639,194,637 SOL, circulating 594,326,931, non-circulating 44,867,705 (RPC `getSupply`, read 2026-12-13 14:16 UTC); inflation 3.51% a year, all to validators and stakers (RPC `getInflationRate`). Unlock schedule: not researched (the brief does not use it, and no unlock claim is made anywhere in this file); do not air any unlock statement off this document.
- **Row 5, derivatives:** skipped on purpose; the brief has no trading beat. Event window rule checked: not an all-time high, 24h move minus 1.30%, no unlock event, so no window pull was required. Worth knowing: SOL printed its 365-day low, $56.57, on 2026-12-06 (CoinGecko daily series, `research/coingecko-solana-365d.json`).
- **Row 6, listings:** skipped; a rank-7 asset listed everywhere, no listing claim in the brief.
- **Row 7, team and operators:** Solana Foundation (Lily Liu, President; Rachel Conlan, Chief Strategy Officer; Nick Ducoff, GM, Institutional); Anza (the Agave client, built Alpenglow); the Firedancer team (second client). Sources in section 3.
- **Row 9, catalysts with a stated cause:** none. The price fell after both announcements along with the whole market (section 5). No source ties any price move to the DTCC or Zelle news.
- **Row 10, peers:** in section 5.
- **Row 13, what holding SOL earns:** staking. Gross issuance yield about 5.4% a year before validator commission, and before any priority-fee or MEV share (my calc: 3.51% inflation x 639.2 million total supply / 414.3 million staked). Bitwise's launch release cited "over 7%" average staking rewards as of 2025-10-22: stale, do not air. The ETFs above stake part or all of their SOL (BSOL intends 100%; MSOL "a portion").
- **Row 14, the project's own recent posts (solana.com/news, read 2026-12-13):** 2026-11-12 "DTCC Tokenization Service to Connect with Solana"; 2026-11-16 "Solana 1.0: Dropping -beta, and what comes next"; 2026-11-18 "Day 1 at Breakpoint 2026: Mainnet 1.0, Zelle, and London's Crypto Moment". X posts not opened (login wall); the news index page itself was not walked for December items (429), so anything Solana posted after 2026-11-18 is unread: [VERIFY] before recording.

---

## 3. People, orgs, dates

| Name (persona spelling) | Who / what | Evidence |
|---|---|---|
| **DTCC** (The Depository Trust & Clearing Corporation) | US post-trade market infrastructure: clearing, settlement, custody | dtcc.com release 2026-11-12 |
| **DTC** (The Depository Trust Company) | DTCC's depository subsidiary; holds the $114 trillion; operates the Tokenization Service | DTCC go-live release 2026-10-28 |
| **DTCC Tokenization Service (DTS)** | The service; live 2026-10-28 on Canton and Besu | same |
| **Frank La Salla** | President and Chief Executive Officer of DTCC | DTCC release 2026-11-12 |
| **Brian Steele** | Managing Director, President of DTCC Clearing & Securities Services | same |
| **Nadine Chakar** | Managing Director, Global Head of DTCC Digital Assets | same |
| **Nick Ducoff** | GM, Institutional, Solana Foundation | same; solana.com DTCC post |
| **Zelle** | US payments network; "owned and operated by Early Warning Services, LLC" | Early Warning release 2026-02-11 |
| **Early Warning Services, LLC** | Zelle's network operator; owned by Bank of America, Capital One, JPMorgan Chase, PNC Bank, Truist, U.S. Bank, Wells Fargo | Early Warning release 2026-06-11 |
| **Cameron Fowler** | CEO of Early Warning | same |
| **Alexandra (Alex) Lang** | Zelle, VP of Digital Asset Partnerships and Strategy; the speaker of the Solana announcement | stage video (self-introduction); title per solana.com Day 1 recap |
| **Denise Leonhard** | General manager of Zelle | Early Warning release 2026-02-11. Her Breakpoint quotes were WITHDRAWN (Cointelegraph note): do not quote her on Solana |
| **ZelleUSD (ZLUSD)** | Zelle's US dollar stablecoin, unveiled 2026-06-11 | Early Warning release |
| **Anchorage Digital Bank, N.A.** | Issuer of ZLUSD; also issuer of Western Union's USDPT | anchorage.com attestation page; Western Union IR release |
| **Solana Foundation** | Publisher of solana.com; host of Breakpoint | solana.com |
| **Lily Liu** | President, Solana Foundation | solana.com Day 1 recap |
| **Rachel Conlan** | Chief Strategy Officer, Solana Foundation | solana.com Day 1 recap |
| **Anza** | Team behind the Agave validator client and Alpenglow | solana.com 1.0 post; Lily Liu on stage |
| **Firedancer** | Independent second validator client; speaker Michael McGee | solana.com 1.0 post; YouTube title "Firedancer: You Are Here - Michael McGee, Firedancer" |
| **Breakpoint 2026** | Solana's conference, Olympia London; Day 1 = Monday 2026-11-16; "More than 6,000 community members and 250 institutions" | solana.com Day 1 recap; Cointelegraph and Crypto Briefing date the Zelle session 2026-11-16. Search results give the event dates as November 15 to 17 ([VERIFY]) |
| **Bitwise / BSOL**, **Morgan Stanley / MSOL** | US spot SOL funds confirmed from opened sources | Bitwise newsroom; The Block |
| **Forward Industries (FWDI)** | Largest public-company SOL holder | its 2026-11-10 release (via Finviz) |
| **Western Union / USDPT** | Dollar stablecoin live on Solana since 2026-05-04 | Western Union IR release |
| **Canton Network, Besu, Stellar, Arc (Circle)** | The other networks on DTCC's list | DTCC PDF |

Key dates: 2025-10-28 (BSOL) · 2026-05-04 (USDPT) · 2026-06-11 (ZelleUSD unveiled) · 2026-07-28 (MSOL) · 2026-10-21 (Alpenglow) · 2026-10-28 (DTS live) · 2026-11-12 (DTCC and Solana) · 2026-11-16 (Solana 1.0; Zelle on stage) · second half of 2027 (DTCC on Solana).

Terminology for captions/graphics: Solana, ticker SOL / $SOL. DTCC (all caps); DTC is the subsidiary, not a typo. Zelle (never "Zell", which is how speech-to-text hears it, and never "Zebu", which is how YouTube's captions hear it). ZelleUSD, ticker ZLUSD. Anchorage Digital Bank. Alpenglow (one word; speech-to-text writes "Alpine Glow"). Firedancer (one word). Agave. Votor and Rotor. Breakpoint. Canton Network. On-screen dates as dates, never "this week" or "today". No em dashes. Never "DTCC launched on Solana": "announced plans", "planned for the second half of 2027". Never "Zelle is live on Solana": "is building", "is testing".

---

## 4. Do-not-air numbers

| Claim (popular) | Why not | What to say instead |
|---|---|---|
| "DTCC is live on Solana" / "Wall Street stocks now trade on Solana" | DTCC's own release: "announced plans", "planned for the second half of 2027". The service is live only on Canton and Besu. Tokens move between "DTC-registered wallets" with "transfer restrictions", not open retail trading | "DTCC announced plans to connect its tokenization service to Solana in the second half of 2027" |
| "$114 trillion is coming to Solana" | $114 trillion is everything DTC holds in custody. Only eligible securities can be tokenized, only if a participant chooses to, and the Solana scope is not specified | "DTCC holds $114 trillion of securities. It is opening a path for some of them to move as tokens, and Solana is on that path" |
| "DTCC just put $30 trillion on-chain" (a La Salla line that circulates, seen in search results only) | About $30 trillion is what is ELIGIBLE ("assets available to be tokenized", DTCC PDF). CoinDesk: the figure "measures eligibility, not assets already onchain" | "about $30 trillion of securities are eligible" (only if needed) |
| "DTCC chose Solana" said as if exclusive or first | Solana is the fifth network DTCC has named. Canton and Besu are live; Stellar and Arc are anticipated in 2027; DTCC says more L1s and L2s will follow | "DTCC added Solana to the list", "Solana is one of five networks named so far" |
| "34 securities" or "25 securities" at launch | DTCC's own materials disagree: the PDF (file dated 2026-10-16) says 25; the live web page says 34 (read 2026-12-13) | Leave the count out |
| "Zelle is live on Solana" / "you can send ZelleUSD today" | No launch date anywhere. Zelle's own words on stage: "some of the testing that we are doing". No Solana mint address published (Solana Compass) | "Zelle is building its stablecoin on Solana" |
| "Zelle sent $1.25 million on Solana mainnet" | The $1.25 million figure is Solana Foundation's recap wording. In the stage audio the demo shows "a $5 million Zelle USD balance" between a "Bank Alpha" and a "Bank Beta", and Zelle calls it testing. Crypto Briefing reports devnet (secondary) | "Zelle showed a test transfer on stage where the amount is hidden from the public" (use $1.25 million only attributed to Solana Foundation, and never with "mainnet" or "real customer") |
| "Zelle's 150 million users" or any USER count | Early Warning publishes ACCOUNTS: "A record 100 million bank and credit union accounts used Zelle in December" (2025). No user count found | "100 million accounts used Zelle in a single month" |
| "Zelle did over 2 billion transactions last year" (said on stage) | Early Warning's release says "4.2 billion total transactions" for 2025. The stage figure does not match the company's own release | "4.2 billion transactions in 2025" (primary) |
| Denise Leonhard's lines ("we needed a partner that can also deliver at massive scale internationally", "trust, security, proven infrastructure is the reason why we chose Solana") | Cointelegraph removed them on 2026-11-23 "at the Solana Foundation's request": the video "hadn't been approved for publication". They still sit in Solana Compass and other write-ups | Quote Alexandra Lang from the published stage video instead |
| "ZelleUSD launches in India on Solana" | The June release makes India the first corridor and says ZLUSD supports "other markets". No source links India, ZelleUSD and Solana | "India is Zelle's first international corridor; the stablecoin on Solana is for the markets after that" (or leave India out) |
| "Zelle chose Solana for its uptime" / "for speed and low cost" as Zelle's words | Zelle's on-record reasons are "to deliver payments at scale" and "the features and the growing stablecoin ecosystem". Speed, cost and uptime are Solana Foundation's and the press's framing | Use Lang's words; attribute speed and low fees to Solana or DTCC |
| "Both in the same week" as on-screen copy | Thursday 2026-11-12 and Monday 2026-11-16: four days apart, two calendar weeks | "four days apart", "within five days", or the two dates |
| "Money is pouring into Solana ETFs" / "record inflows" | Farside: 6 of the last 13 trading days at zero, the period net about minus $20 million; one tracker (not opened) has November 2026 at a net outflow | "more than $1.3 billion has gone into US spot SOL funds since they launched" [VERIFY] |
| "$4 billion in Solana staking ETFs" (Rachel Conlan on stage, 2026-11-16) | Cannot be reconciled with Farside's US figure (cumulative net flow $1.384 billion); it may count non-US products or a different date. Scope unknown | Use the Farside figure, labeled US |
| "Stablecoins on Solana are at a record" | DefiLlama: $13.25 billion on 2026-12-13 vs $16.28 billion on 2025-12-13, down 18.6% | "about $13 billion of stablecoins sit on Solana, up from under $2 billion at the start of 2024" |
| "Real-world assets on Solana at a record $5 billion" (stage, 2026-11-16) | rwa.xyz shows $4.44 billion on 2026-12-13, down 6.84% in 30 days | "over $4 billion", or lead with the 1.1 million holders |
| "Finality IS 150 milliseconds" stated as a measurement | Solana's page: "targets roughly 150 milliseconds", "~150ms Target finality". No measured mainnet figure found in a primary source | "about 150 milliseconds, down from about 13 seconds" attributed to Solana, or "a target of" |
| "Solana does a million transactions per second" | Firedancer's own speaker calls that a demo; he says the live chain does "around 2,000". The RPC read was 1,161 per second | "over a thousand real transactions every second" [VERIFY] |
| "Solana never goes down" / "100% uptime" | Solana's own stage line is narrower: "when 29% of stake dropped out, the blocks kept coming" (August 2026). History before February 2024 includes outages | "the network kept producing blocks even when 29% of its stake dropped offline in August" |
| "Thousands of validators" | 654 validators at the Alpenglow genesis block (solana.com); 639 voting at read (RPC) | Leave the count out, or "over 600 validators" [VERIFY] |
| "Firedancer runs X% of the network" as a standing fact | 18% was a stage figure (November 2026). And Solana's Alpenglow page says "Firedancer and Frankendancer were not supported for the migration", which sits oddly next to it; the sequence was not resolved from a primary source | "a second, independent validator client is now live" |
| Any SOL price target (for example the Breakpoint session titled "Bitwise's New Solana Price Target") | Hard constraint: no price target or promised return | Mike's conviction, first person |
| "SOL pumped on the news" | $83.24 on 2026-11-12, $72.71 on 2026-11-16, $57.45 on 2026-12-13 (CoinGecko). It fell, with the whole market | Say nothing about the price reaction, or say plainly that the price has not moved yet |
| "Morgan Stanley: the first US bank with a Solana ETF" | Single-source claim in search results; the opened report does not make it | "Morgan Stanley launched its own Solana fund in July 2026" |
| "Visa settles in a Solana stablecoin" | Lead only; neither the Visa nor the Anchorage release was opened, and coverage says the settlement chain is not specified | Leave out |
| "More than 19 banks are moving money on Solana" (a moderator's line in a Breakpoint panel, captions only) | Unverified stage remark about Fiserv's platform; no primary source opened | Leave out |
| "Solana staking pays 7%" | Bitwise's figure as of 2025-10-22. Today's gross issuance yield is about 5.4% before commission (my calc) | Leave out (no yield talk in the brief) |

**Conflicts list (both values, both sources):**
- Ducoff quote: "Institutions choose Solana" (dtcc.com) vs "Institutions chose Solana" (solana.com). Use DTCC's.
- Securities at DTS launch: 25 (DTCC PDF) vs 34 (dtcc.com/digital-assets/tokenization).
- Zelle transactions "last year": "over two billion" (Lang on stage) vs "4.2 billion" (Early Warning release).
- Zelle institutions: "more than 2,300" (February 2026 release) vs "over 2,400" (June 2026 footnote; stage, November 2026). Use 2,400, the newer.
- Old finality: "about 12.8 seconds" (solana.com Alpenglow page) vs "about 13 seconds" (stage; Day 1 recap). Either, rounded.
- Stablecoins on Solana: $13.25 billion (DefiLlama chart endpoint) vs $12.88 billion (DefiLlama chains endpoint) vs $12.89 billion (rwa.xyz), all 2026-12-13; Token Terminal $13.9 billion on 2026-11-14 (via Cointelegraph). Say "about $13 billion".
- Forward Industries holdings: 8,727,694 SOL (its release; CoinGecko) vs 8,856,975 (DefiLlama per a search result, not opened). Use the release.
- ICE at Breakpoint: "ICE's custody arm featured a new partnership with Abra" (solana.com recap) vs "ICE announced new onchain lending infrastructure" (Solana's X post, search snippet). Not resolved; leave ICE out or use the recap's wording.
- SOL circulating supply: CoinGecko 594,326,946 vs RPC `getSupply` 594,326,931 (same within seconds). No real conflict.

---

## 5. Market snapshot

Pulled 2026-12-13 14:16 UTC from https://api.coingecko.com/api/v3/coins/solana (CoinGecko `last_updated` 14:14:55 UTC); peers 14:23 UTC from `/coins/markets`. Raw JSON in `research/`. All [VERIFY] at render.

| Figure | Value at read | Note |
|---|---|---|
| SOL price | $57.45 | [VERIFY] |
| 24h / 7d / 30d / 1y change | minus 1.30% / minus 5.37% / minus 29.46% / minus 56.84% | [VERIFY] |
| Market cap | $34.14 billion, rank 7 | [VERIFY] |
| Fully diluted valuation | $36.72 billion | [VERIFY] |
| 24h volume | $1.69 billion | [VERIFY] |
| All-time high | $293.31 on 2025-01-19 (now 80.4% below) | primary, not drifting (the percent drifts) |
| All-time low | $0.500801 on 2020-05-11 | primary, not drifting |
| Circulating / total supply | 594,326,946 / 639,194,658 SOL; no maximum | [VERIFY] |
| SOL on 2026-11-12 (DTCC news) | $83.24 | CoinGecko daily series |
| SOL on 2026-11-16 (Zelle, Solana 1.0) | $72.71 | CoinGecko daily series |
| 365-day high / low | $146.51 on 2026-01-15 / $56.57 on 2026-12-06 | CoinGecko daily series |
| Change since the DTCC news | minus 31.0% (my calc, 57.45 / 83.24) | [VERIFY] |
| US spot SOL ETFs, cumulative net flow (7 funds) | $1,384 million through 2026-12-11 | Farside [VERIFY] |
| US spot SOL ETF total net assets | $1.04 billion as of 2026-12-01 | search result only, NOT opened: [VERIFY], do not air as is |
| SOL held by public companies | 18,822,495 SOL, 24 companies, $1.08 billion, 3.17% of circulating | CoinGecko treasury feed, 14:17 UTC [VERIFY] |
| Stablecoins on Solana | $13.25 billion (rank 4 by chain) | DefiLlama, 14:16 UTC [VERIFY] |
| RWA on Solana (ex stablecoins) | $4.44 billion; 1,142,428 holders | rwa.xyz, as of 12/13/2026 [VERIFY] |
| Solana DeFi TVL | $4.04 billion (rank 2) | DefiLlama, 14:16 UTC [VERIFY] |
| Transactions per second (last 60 min) | 1,161 | Solana RPC, 14:16 UTC [VERIFY] |
| Staked SOL | 414.3 million (64.8% of total supply) | Solana RPC, 14:16 UTC [VERIFY] |
| DTCC: securities in custody (2025) | $114 trillion | primary, not drifting |
| DTCC: transactions processed (2025) | $4.7 quadrillion | primary, not drifting |
| Zelle: payments in 2025 | $1.2+ trillion; 4.2 billion transactions | primary, not drifting |
| Zelle: accounts active in Dec 2025 | 100 million | primary, not drifting |

**Peers at the same read (context for Open question 1: the whole market is down, not just SOL)** [VERIFY]:

| Asset | Rank | Price | Market cap | 30d | 1y |
|---|---|---|---|---|---|
| Bitcoin | 1 | $47,840 | $962.8 billion | minus 30.8% | minus 47.0% |
| Ethereum | 2 | $1,479.81 | $181.0 billion | minus 24.4% | minus 52.5% |
| BNB | 5 | $450.69 | $59.3 billion | minus 29.5% | minus 49.4% |
| XRP | 6 | $0.784 | $50.0 billion | minus 23.0% | minus 61.4% |
| **Solana** | 7 | $57.39 | $34.1 billion | minus 28.8% | minus 56.8% |
| Tron | 9 | $0.276 | $26.3 billion | minus 11.9% | plus 1.1% |
| Stellar (DTCC's 2027 network) | 20 | $0.1246 | $4.4 billion | minus 15.1% | minus 47.4% |
| Canton (DTCC's live network) | 28 | $0.0693 | $2.8 billion | minus 21.7% | minus 2.8% |

Solana's market cap is 3.5% of Bitcoin's and 18.8% of Ethereum's (my calc from the table).

---

## 6. Clip candidates

Every real VIDEO CLIP of someone saying a thing this video could splice in with their own voice (`skills/clip-inserts/clip-inserts.md`; considered on every video, Mike 2026-10-09). All four are from Solana's official YouTube channel (channel id UC9AdQPUe4BdVJ8M9X7wxHUA). Runtime warning for the strategist: the delivered cut may not pass 4:30 including any clip insert, so at most one short clip fits.

| ID | Who / what is said (verbatim, opened) | Source URL + window | Length | Context check | Supports |
|---|---|---|---|---|---|
| CLIP-1 | Alexandra Lang, Zelle (VP of Digital Asset Partnerships and Strategy): "And so we're here today to talk about our partnership with Solana. Solana is a partner we chose because we're here to deliver payments at scale." | https://www.youtube.com/watch?v=-1Hi3KdfY28 about 4:22.3 to 4:32.6 (tight cut, second sentence only: about 4:27.6 to 4:32.6, 5.0 s) | 10.3 s (or 5.0 s) | IN CONTEXT. Words checked against the audio (local transcription of the pulled section) and YouTube's captions. Just before, she introduces ZelleUSD "developed in partnership with Anchorage Digital"; just after, she says Solana "presents the features and the growing stablecoin ecosystem that gives us a great place to build", then frames everything that follows as "testing". The cut does not overstate: she says "partnership" and "chose", not "launched". The caption must still say this is an announcement of what Zelle is BUILDING, no launch date. Window timing is the YouTube clock from captions, corrected with word timings, within about half a second: snap to the silence at capture. Video is public on Solana's channel (271 views at read); this is NOT the withdrawn Leonhard video | T3, pillar 2 |
| CLIP-2 | Alexandra Lang, Zelle: "Because sending money around the world is a pain. It's complex, it's fragmented, and it's often unfamiliar." | same video, about 3:26.7 to 3:34.7 | 8.0 s | IN CONTEXT. Audio checked. It is her answer to her own question "So why are we focused here?"; the next line is the remittance-speed point. A clean setup line with no claim in it. Does not mention Solana, so it only works paired with CLIP-1 or a card | pillar 2 (the problem) |
| CLIP-3 | Lily Liu, President, Solana Foundation: "So today I want to share that Solana is out of beta." | https://www.youtube.com/watch?v=Hi41dED39O0 about 3:52.8 to 3:57.5 | about 4.5 s | Words from YouTube's captions ONLY (the audio pull for this video stalled): RE-HEAR at capture. Context: she opens with "for six years we've all said the same two words, mainnet beta", then this line, applause, then "We are moving from mainnet beta to mainnet 1.0". Risk if cut short: a viewer may hear "out of beta" as a new upgrade; Solana's own post says "this is the same network, nothing changes" for users. The caption should say it is the name change that recognizes Alpenglow and Firedancer | pillar 4 |
| CLIP-4 | Lily Liu, President, Solana Foundation: "And we have 150 millisecond finality. This is a big deal. Since Alpenglow just a few weeks ago, transactions are final in the blink of an eye, down from about 13 seconds." | same video, about 5:32.2 to 5:43.5 | about 11 s | Words from YouTube's captions ONLY (captions write "Alpine Glow"): RE-HEAR at capture. In context it is the last of four items she lists for what 1.0 means; she continues "So that's a roughly 85 X improvement on a live network 24/7." She states 150 ms as achieved; Solana's own page calls it a target ("targets roughly 150 milliseconds"). If used, the resume line or caption carries "target" | pillar 4 |
| (none for DTCC) | searched: a video of Frank La Salla, Brian Steele or Nadine Chakar saying the Solana news. Found none. The 2026-11-12 announcement is a written release. Leads seen in search results only, NOT opened, neither about Solana: Bloomberg video 2026-02-17 "Blockchain Can Mitigate Counterparty Risk: DTCC CEO"; a CNBC appearance on the SEC no-action letter (2025). DTCC's YouTube channel was not walked. Also checked: Solana's channel listing (150 newest videos, filtered for DTCC: none) | | | | pillar 1 |
| (not usable) | Denise Leonhard, Zelle general manager, on why Zelle chose Solana | no public video located | | Cointelegraph removed her quotes 2026-11-23 because the video "hadn't been approved for publication". Do not hunt for or use a circulating cut | pillar 2 |

---

## CHART-SOURCE INDEX

| ID | Chart / graphic | Seen in / source | Build mode |
|---|---|---|---|
| C1 | THE system-design diagram: "DTC, $114 trillion in custody" node feeding "DTCC Tokenization Service (live 2026-10-28)", arrows out to five network tiles: Canton (LIVE), Besu, DTCC private (LIVE), Stellar (2027), Arc (2027), Solana (second half of 2027, the tile that lights up in Solana purple #9945FF / green #14F195). Side label: "20 DTC Participants signed". Every label traces to section 2, pillar 1 | section 2, pillar 1 (DTCC releases + PDF) | **code** (Type 2, animated states: packets along paths, Solana tile lighting last) |
| C2 | Zelle money-flow diagram (WHITEBOARD-beat candidate, `mograph-solana` pen): US bank account, "Zelle network (7 owner banks, 2,400+ banks and credit unions)", "ZelleUSD (ZLUSD), issued by Anchorage Digital Bank", Solana rail, recipient abroad. Second state: the confidential transfer, amount hidden from the public chain, visible to "the bank" and "the Zelle network operator". Badge: "IN TESTING, no launch date" | section 2, pillar 2 (stage video, Early Warning releases, Anchorage page) | **code** (Type 2 / whiteboard beat) |
| C3 | DTCC scale count-ups: "$114 trillion in custody", "$4.7 quadrillion processed in 2025" | section 2, pillar 1 (DTCC release boilerplate) | **code** (Type 1 animated) |
| C4 | Zelle scale count-ups: "$1.2 trillion+ sent in 2025", "4.2 billion transactions", "100 million accounts in one month", "7 owner banks" (ring of seven bank-name discs, text only) | section 2, pillar 2 (Early Warning releases) | **code** (Type 1 animated) |
| C5 | "Chips on the table" tiles, ring fills and count-ups: US spot SOL ETFs "$1.38 billion net inflow since launch"; "24 public companies, 18.8 million SOL"; "Western Union's USDPT live on Solana since 2026-05-04"; "1.1 million holders of real-world assets" | section 2, pillar 3; section 5 | **code** (Type 1 animated) [VERIFY every number at render] |
| C6 | The timeline for the close: 2025-10-28 BSOL · 2026-05-04 USDPT · 2026-06-11 ZelleUSD unveiled · 2026-07-28 MSOL · 2026-10-21 Alpenglow · 2026-10-28 DTS live · 2026-11-12 DTCC and Solana · 2026-11-16 Solana 1.0 and Zelle · second half of 2027 DTCC on Solana. Shipped items solid, planned items outlined | section 2, pillar 5 | **code** (Type 1 animated) |
| C7 | Before / after bars: finality "about 12.8 s" to "about 150 ms (target)"; block time "400 ms" to "200 ms" | section 2, pillar 4 (solana.com/upgrades/alpenglow) | **code** (Type 1 animated) |
| C8 | Stablecoins on Solana, the long view: $1.83 billion (2024-01-01), $5.09 billion (2025-01-01), $14.25 billion (2026-01-01), $13.25 billion (2026-12-13). Honest shape: big rise, then flat to down | DefiLlama `stablecoincharts/Solana` (`research/llama-stablecoincharts-solana.json`) | **code** (Type 1 animated) [VERIFY]; or **screencap** of https://defillama.com/stablecoins/Solana |
| C9 | Receipt: DTCC press release headline and sub-headline ("DTC-tokenized assets expected to be available on Solana in the second half of 2027.") | https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-to-connect-with-solana | **screencap** |
| C10 | Receipt: the La Salla quote paragraph as printed | same URL (crop to the paragraph) | **screencap** |
| C11 | Receipt: Solana Foundation's post "DTCC Tokenization Service to Connect with Solana" | https://solana.com/news/dtcc-tokenization-service-to-connect-with-solana (429s to automation; capture in a real browser) | **screencap** |
| C12 | Receipt: Breakpoint Day 1 recap, the "Day 1 Highlights" bullet on Zelle | https://solana.com/news/day-1-at-breakpoint-2026-mainnet-1-0-zelle-and-londons-crypto-moment | **screencap** |
| C13 | Receipt: frame of the stage video "Breakpoint 2026: Zelle Goes Global" (Lang on stage, the "Zelle x Solana" slide if one is on screen at about 4:22) | https://www.youtube.com/watch?v=-1Hi3KdfY28 | **screencap** (or the CLIP-1 capture) |
| C14 | Receipt: Early Warning release "Zelle Posts 20% Growth with $1.2 Trillion Sent" (the four bullet stats) | https://www.earlywarning.com/press-release/zelle-posts-20-growth-12-trillion-sent-far-outpacing-consumer-spending-and-cementing | **screencap** |
| C15 | Receipt: DTCC go-live release, the paragraph listing the 20 DTC Participants | https://www.dtcc.com/press-releases/2026/dtcc-tokenization-service-goes-live | **screencap** |
| C16 | Receipt: DTCC "Scope at Launch and What's Next" one-pager, the "Blockchain Networks" row (note: it predates the Solana news and does not show Solana) | DTCC PDF (URL in the access notes) | **screencap** |
| C17 | Receipt: Farside SOL ETF flow table, "Total" row | https://farside.co.uk/sol/ | **screencap** [VERIFY] |
| C18 | Receipt: solana.com Alpenglow page header ("Live on Mainnet", "~150ms Target finality, down from 12.8 seconds") | https://solana.com/upgrades/alpenglow | **screencap** |
| C19 | OPTIONAL, only if the close wants a market beat: SOL price chart. Be aware it shows a fall from about $83 to about $57 since the DTCC news | https://www.coingecko.com/en/coins/solana or TradingView SOLUSD | **screencap** [VERIFY]; never restyle |

Guardrail reminder (charts.md section 2): no number on screen comes from an image model. Code-built graphics are text-accurate and trace to section 2; everything else is a real-site capture.

---

## Open questions for Mike

1. **Brief contradiction check (the one that matters): the thesis vs the tape.** The brief says smart money "is putting its chips down now" and the working title says "All In". What the sources support: institutions are BUILDING on Solana and LISTING Solana products (DTCC's plan, Zelle's build, Morgan Stanley's fund, Western Union's live stablecoin). What they do not support: money flowing into SOL right now. SOL is $57.45, down 31.0% since the DTCC news and 56.8% in a year, at its 365-day low a week ago; US spot SOL ETF flows were flat to slightly negative over the last 13 trading days; stablecoins on Solana are down 18.6% from a year ago; Forward Industries' net asset value fell from $870.4 million to $600.3 million in 40 days. The whole market is down with it (Bitcoin minus 30.8% in 30 days). The angle survives, and arguably gets stronger, as "the builders are laying the rails while the price is on the floor, before the products go live". Recommendation: frame smart money as the institutions building, keep "All In" as Mike's title call, and decide whether the script names the drawdown out loud (it makes "before the products go live" land) or leaves price out entirely.
2. **"The same week":** Thursday 2026-11-12 and Monday 2026-11-16 are four days apart but in different calendar weeks. Recommendation: say "four days apart" or "within five days".
3. **Zelle has no press release naming Solana.** The news rests on Zelle's executive on Solana's stage (public video on Solana's channel) and on Solana Foundation's recap. Both are solid, but the on-screen receipt will be Solana's page or the video frame, not a Zelle document. Fine to proceed?
4. **The $1.25 million demo figure** comes from Solana Foundation's recap only; the stage audio shows a $5 million test balance between two test banks and Zelle calls it testing. "Devnet" is from one secondary outlet. Recommendation: say "a test transfer where the amount is hidden", skip the dollar figure, skip "devnet".
5. **Zelle launch plan could not be sourced:** no date for ZelleUSD on Solana. The India corridor ("expected before the end of this year") is not tied to ZelleUSD or Solana in the primary release and was not confirmed live as of 2026-12-13. Recommendation: the close says "no launch date yet" for Zelle and puts the dated weight on DTCC's second half of 2027; re-check the Early Warning newsroom before recording in case India goes live.
6. **Which securities reach Solana** is not stated by DTCC ("eligible DTC-custodied assets"). The script should not say "stocks on Solana in 2027" as a certainty; "tokenized securities" is DTCC's own term.
7. **Not opened, tagged [VERIFY] in the file:** the US spot SOL ETF total net assets figure; the issuer names behind FSOL, GSOL, VSOL, SOEZ and TSOL; DTCC's 2026-05-27 Stellar release ("first half of 2027"); the Baillie Gifford launch date; the Visa and USDPT item; Solana's and Anza's X posts; anything Solana published after 2026-11-18.
8. **Clip audio:** the Zelle clip (CLIP-1, CLIP-2) words were checked against the audio. The Lily Liu clips (CLIP-3, CLIP-4) were read from YouTube's captions only because the audio pull stalled; they need a re-hear at capture. Given the 4:30 ceiling, is a clip insert wanted at all? If yes, CLIP-1 (5 to 10 seconds) is the one that carries a pillar.
9. **Stage numbers that could not be reproduced** (2.2 million daily active wallets, 217 million transactions on the peak day, $370 million quarterly app revenue, $4 billion in staking ETFs, RWA "record $5 billion"): leave out, or air only as "Solana Foundation said on stage on 2026-11-16". Recommendation: leave out; the file has reproducible numbers for the same points.
10. **Unlock schedule and derivatives were not researched** (the brief has no use for them). If Mike wants a risk line in the video, say so and they get pulled.
