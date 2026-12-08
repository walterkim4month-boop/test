# 지킬 기능 체크리스트 — bakerydemo (2022 원본, 서버 8040에서 직접 확인한 것)

한 줄 = 「유저가 하는 일 → 보이는 결과」. 이 목록이 4부에서 기능 중심 테스트가 된다.
값은 지금(2022 원본)이 실제로 낸 결과다. 옳은 값인지는 따지지 않는다. 확인은 2026-12-08에 원본 서버로 했다.

## 요청에 있던 여덟 줄

- 메뉴: 홈 `/`에 「Welcome to the Wagtail Bakery!」가 보이고, 위 메뉴(Breads · Locations · Blog · Gallery · Contact Us · About)로 `/breads/` `/locations/` `/blog/` `/gallery/` `/contact-us/` `/about/`에 간다 — 여섯 화면 모두 열린다(200)
- 메뉴: 좁은 화면에서는 ☰ 단추(`navbar-toggle`, 「Toggle navigation」)로 메뉴가 열린다 — jQuery 1.12.4와 bootstrap.js에 기댄다. 테스트는 단추와 메뉴 마크업까지만 확인하고, 열리는 동작은 사람이 브라우저에서 창을 좁혀 본다
- 블로그: `/blog/` 글 목록의 순서가 그대로다 — The Great Icelandic Baking Show · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast
- 블로그: 태그를 누르면 그 태그의 글만 남는다 — 태그 여덟(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast). 예: `/blog/tags/baking`은 「Viewing all blog posts by baking」와 The Greatest Thing Since Sliced Bread 한 편
- 빵: 빵마다 원산지와 종류가 보인다 — Bolani(Afghanistan · Flatbread), Black bread(Scandinavia · Rye bread), Bhakri(India와 Pakistan 두 줄 · Unleavened Flatbread)
- 매장: 영업시간과 영업 상태 문구가 보인다 — 요일별 시간(예: 아크라네스 MON 9 a.m. - 6 p.m. … SUN Closed)과 「This location is currently open」/「Sorry, this location is currently closed」. 영업 상태는 지금 시각으로 정해지니 테스트는 시각을 고정한다
- 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 — `/search/?q=bread`는 Bread Bagel · Bread Black bread · Blog post 네 편(Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread), `/search/?q=baking`은 Bread Bammy · Blog post 세 편
- 검색: 맞는 것이 없으면 「No results found」, 검색어가 없으면 「You didn’t search for anything!」가 보인다 — `?q=zzzzzz`와 `/search/`
- 문의: `/contact-us/`에 Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body가 있고, 보내면 「Thanks! We've received your message and will get back to you shortly.」가 보인다
- 외부 연동 API: `/api/v2/pages/` 응답은 `meta.total_count`가 30이고, 항목마다 `id` · `meta`(`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`) · `title`이 있다 — 첫 항목은 60 base.HomePage 「Welcome to the Wagtail Bakery!」, 한 번에 20개이고 `?offset=20`은 10개
- 외부 연동 API: `/api/v2/images/`의 `meta.total_count`가 37이다
- 데이터: DB의 페이지와 이미지가 그대로다 — 페이지 30개 · 이미지 37개(위 API로 센 값)

## 확인하면서 더한 것

- 없는 주소는 404다 — `/missing-page/`
- 매장 목록 `/locations/`에 여섯 곳(akranes · new-york · hofn · reykjavik · wellington · london)이 있고, 각 매장 화면이 열린다
- 블로그 글 상세와 빵 상세는 목록의 링크로 열린다 — 빵 목록 링크 11개

## 점검 프롬프트로 더한 것 (요청 · 코드에 견줘 빠진 기능을 찾아 화면에서 확인한 것)

- 갤러리: `/gallery/`에 그림이 열한 장 보인다
- About: `/about/`에 「About」 제목과 「Welcome to the Wagtail Demo Site!」로 시작하는 본문이 보인다
- 블로그 글 상세: 목록의 글을 누르면 제목과 본문이 보이고, 그 글의 태그가 링크로 달려 있다 — 예: `/blog/icelandic-baking/`은 「The Great Icelandic Baking Show」, 태그 grain · fermentation
- 블로그 태그 모음: `/blog/tags/`에 태그 목록이 보인다
- 빵 목록: `/breads/`가 빵 열한 개를 보이고, 쪽 나누기가 있다 — 첫 줄이 Bolani 순서(최근 발행 순)
- 빵 상세: 빵 이름 · 설명 · Origin · Type이 보인다 — Bolani는 「Perakai is made for special occasions…」
- 푸터: 모든 화면 맨 아래에 최근 블로그 글 제목들과 「Copyright The Wagtail Bakery , 2019. All rights reserved.」가 보인다
- 사이트맵: `/sitemap.xml`에 주소 30개가 나온다
- 외부 연동 API: `/api/v2/documents/`는 `total_count` 0과 빈 `items`다

## 확인하지 못한 것(추측)

- 위 매장 여섯 곳이 `/locations/` 화면에는 나오는데 `/api/v2/pages/`의 앞 스무 항목에는 Hof · Reykjavik · Vik · Selfoss · Höfn · Akranes로 나온다. 왜 다른지 확인하지 않았다 — 2부 차이 분석에서 볼 것
- ☰ 메뉴가 실제로 열리는 동작(자바스크립트)은 이 환경에서 브라우저로 보지 못했다
