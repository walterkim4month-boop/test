"""기능 중심 테스트(기능 고정). 한 테스트 = notes/keep.md의 한 줄.

각 테스트 바로 위 주석은 그 테스트가 지키는 기능이다(notes/keep.md의 말 그대로).
기대값은 2022 원본이 낸 값이다(tests/expected/features.json).
"""
import re

from .base import FeatureTestCase, frozen_now, soup_of, squash

MENU_URLS = ["/", "/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/"]


class MenuAndPagesTests(FeatureTestCase):
    # 메뉴: 홈에 「Welcome to the Wagtail Bakery!」가 보이고, 위 메뉴로 여섯 화면에 간다
    def test_menu_links_and_pages_open(self):
        home = self.get("/")
        soup = soup_of(home)
        menu = [
            (squash(li.find("a").find(string=True)), li.find("a")["href"])
            for li in soup.select("#main-navigation ul.nav > li")
        ]
        statuses = {url: self.get(url).status_code for url in MENU_URLS}
        self.check(
            "menu",
            {
                "home_status": home.status_code,
                "welcome": "Welcome to the Wagtail Bakery!" in squash(soup.get_text(" ")),
                "menu": menu,
                "statuses": statuses,
            },
        )

    # 메뉴: 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 (마크업까지만 확인)
    def test_mobile_menu_button_markup(self):
        soup = soup_of(self.get("/"))
        button = soup.select_one("button.navbar-toggle")
        nav = soup.select_one("#main-navigation")
        self.check(
            "mobile_menu",
            {
                "button_text": squash(button.get_text(" ")),
                "target": button.get("data-target"),
                "nav_exists": nav is not None,
                "nav_has_links": len(nav.select("a")) if nav else 0,
            },
        )

    # 없는 주소는 404다
    def test_missing_page_is_404(self):
        self.assertEqual(self.get("/missing-page/").status_code, 404)

    # 푸터: 모든 화면 맨 아래에 최근 블로그 글 제목들과 Copyright가 보인다
    def test_footer_on_pages(self):
        out = {}
        for url in ["/", "/blog/", "/breads/", "/about/"]:
            soup = soup_of(self.get(url))
            footer = soup.select_one('[role="contentinfo"]')
            out[url] = squash(footer.get_text(" ")) if footer else None
        self.check("footer", out)

    # 사이트맵: 주소 30개가 나온다
    def test_sitemap_has_urls(self):
        body = self.get("/sitemap.xml").content.decode("utf-8")
        self.check("sitemap", {"count": len(re.findall(r"<loc>", body))})

    # About: 제목과 본문이 보인다
    def test_about_page(self):
        response = self.get("/about/")
        soup = soup_of(response)
        self.check(
            "about",
            {
                "status": response.status_code,
                "h1": [squash(h.get_text(" ")) for h in soup.select("h1")],
                "body_starts": squash(soup.get_text(" ")).count("Welcome to the Wagtail Demo Site!"),
            },
        )

    # 갤러리: 그림이 열한 장 보인다
    def test_gallery_images(self):
        response = self.get("/gallery/")
        soup = soup_of(response)
        self.check(
            "gallery",
            {"status": response.status_code, "images": len(soup.select("img"))},
        )


class BlogTests(FeatureTestCase):
    # 블로그: 글 목록의 순서가 그대로다
    def test_blog_list_order(self):
        soup = soup_of(self.get("/blog/"))
        self.check("blog_order", [squash(h.get_text(" ")) for h in soup.select(".blog-list h2.blog-list-title")])

    # 블로그: 태그를 누르면 그 태그의 글만 남는다
    def test_tag_filters_posts(self):
        soup = soup_of(self.get("/blog/"))
        tags = [(squash(a.get_text(" ")), a["href"]) for a in soup.select("ul.blog-tags a")]
        per_tag = {}
        for name, href in tags:
            page = soup_of(self.get(href))
            per_tag[name] = {
                "viewing": squash(page.select_one("span.outline").get_text(" ")) if page.select_one("span.outline") else None,
                "titles": [squash(h.get_text(" ")) for h in page.select(".blog-list h2.blog-list-title")],
            }
        self.check("blog_tags", {"tags": tags, "per_tag": per_tag})

    # 블로그 글 상세: 제목과 본문이 보이고, 그 글의 태그가 링크로 달려 있다
    def test_blog_detail(self):
        listing = soup_of(self.get("/blog/"))
        out = {}
        for a in listing.select(".blog-list li.blog-list-item > a"):
            response = self.get(a["href"])
            soup = soup_of(response)
            out[a["href"]] = {
                "status": response.status_code,
                "h1": [squash(h.get_text(" ")) for h in soup.select("h1")],
                "tag_links": sorted(squash(t.get_text(" ")) for t in soup.select("a[href*='/blog/tags/']")),
                "has_body": len(squash(soup.get_text(" "))) > 200,
            }
        self.check("blog_detail", out)

    # 블로그 태그 모음: /blog/tags/에 태그 목록이 보인다
    def test_blog_tags_index(self):
        response = self.get("/blog/tags/")
        soup = soup_of(response)
        self.check(
            "blog_tags_index",
            {
                "status": response.status_code,
                "tag_links": sorted(squash(a.get_text(" ")) for a in soup.select("a[href*='/blog/tags/']")),
            },
        )


class BreadTests(FeatureTestCase):
    def _bread_cards(self, soup):
        return [
            {
                "title": squash(card.select_one("h2").get_text(" ")),
                "meta": [squash(li.get_text(" ")) for li in card.select("ul.bread-meta li")],
                "href": card["href"],
            }
            for card in soup.select(".bread-list a.bread-list-item")
        ]

    # 빵: 빵마다 원산지와 종류가 보인다 / 빵 목록: 열한 개, 쪽 나누기, 첫 줄은 최근 발행 순
    def test_bread_list(self):
        out = {}
        page = 1
        while True:
            response = self.get("/breads/", {"page": page})
            if response.status_code != 200:
                break
            soup = soup_of(response)
            cards = self._bread_cards(soup)
            if not cards:
                break
            out["page%d" % page] = {
                "cards": cards,
                "pagination": [squash(li.get_text(" ")) for li in soup.select("ul.pagination li")],
            }
            page += 1
            if page > 10:
                break
        self.check("bread_list", out)

    # 빵 상세: 빵 이름 · 설명 · Origin · Type이 보인다
    def test_bread_detail(self):
        cards = self._bread_cards(soup_of(self.get("/breads/")))
        out = {}
        for card in cards:
            response = self.get(card["href"])
            soup = soup_of(response)
            out[card["href"]] = {
                "status": response.status_code,
                "h1": squash(soup.select_one("h1").get_text(" ")),
                "introduction": squash(soup.select_one("p.introduction").get_text(" ")) if soup.select_one("p.introduction") else None,
                "meta": [squash(li.get_text(" ")) for li in soup.select("ul.bread-meta li")],
            }
        self.check("bread_detail", out)


class LocationTests(FeatureTestCase):
    def _locations(self):
        soup = soup_of(self.get("/locations/"))
        hrefs = sorted({a["href"] for a in soup.select("a[href^='/locations/']") if a["href"].rstrip("/") != "/locations"})
        return hrefs

    # 매장: 목록에 매장이 있고, 각 매장 화면이 열린다
    def test_location_list_and_pages(self):
        hrefs = self._locations()
        statuses = {href: self.get(href).status_code for href in hrefs}
        self.check("locations", {"hrefs": hrefs, "statuses": statuses})

    def _hours_and_status(self):
        out = {}
        for href in self._locations():
            soup = soup_of(self.get(href))
            status = squash(soup.select_one("p.stand-first").get_text(" ")) if soup.select_one("p.stand-first") else None
            hours = [squash(t.get_text(" ")) for t in soup.select("time.location-time")]
            out[href] = {"status": status, "hours": hours}
        return out

    # 매장: 영업시간이 보인다 / 영업 상태 문구 — 월요일 낮 열려 있는 시각
    def test_hours_and_status_monday_noon(self):
        with frozen_now(2026, 12, 7, 12, 0):
            self.check("location_mon_noon", self._hours_and_status())

    # 매장: 영업 상태 문구 — 월요일 밤 닫힌 시각
    def test_status_monday_night(self):
        with frozen_now(2026, 12, 7, 23, 30):
            self.check("location_mon_night", self._hours_and_status())

    # 매장: 영업 상태 문구 — 일요일 낮
    def test_status_sunday_noon(self):
        with frozen_now(2026, 12, 6, 12, 0):
            self.check("location_sun_noon", self._hours_and_status())


class SearchTests(FeatureTestCase):
    def _results(self, query):
        response = self.get("/search/", {"q": query} if query is not None else {})
        soup = soup_of(response)
        container = soup.select_one("div.col-md-8")
        return {
            "status": response.status_code,
            "results": sorted(squash(h.get_text(" ")) for h in soup.select("div.col-md-8 ul li h4")),
            "message": squash(container.get_text(" ")) if container else None,
        }

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 (bread)
    def test_search_bread(self):
        self.check("search_bread", self._results("bread"))

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 (baking)
    def test_search_baking(self):
        self.check("search_baking", self._results("baking"))

    # 검색: 맞는 것이 없으면 「No results found」
    def test_search_no_result(self):
        self.check("search_none", self._results("zzzzzz"))

    # 검색: 검색어가 없으면 「You didn’t search for anything!」
    def test_search_empty(self):
        self.check("search_empty", self._results(None))


class ContactTests(FeatureTestCase):
    # 문의: Subject · Your Name · Your Email · Purpose · Body가 있다
    def test_contact_form_fields(self):
        soup = soup_of(self.get("/contact-us/"))
        form = soup.select_one("div.form-page form")
        fields = []
        for wrapper in form.select("div.fieldWrapper"):
            control = wrapper.find(["input", "select", "textarea"])
            fields.append(
                {
                    "label": squash(wrapper.find("label").get_text(" ")),
                    "tag": control.name,
                    "type": control.get("type"),
                    "name": control.get("name"),
                    "options": [squash(o.get_text(" ")) for o in wrapper.select("option")],
                }
            )
        self.check("contact_fields", fields)

    # 문의: 보내면 「Thanks! We've received your message…」가 보인다
    def test_contact_submit_thanks(self):
        response = self.client.post(
            "/contact-us/",
            {
                "subject": "빵 문의",
                "your_name": "홍길동",
                "your_email": "hong@example.com",
                "purpose": "Question",
                "body": "내일 아침 식빵이 남아 있나요?",
            },
            follow=True,
        )
        soup = soup_of(response)
        self.check(
            "contact_thanks",
            {"status": response.status_code, "text": "Thanks! We've received your message and will get back to you shortly." in squash(soup.get_text(" "))},
        )


class ApiTests(FeatureTestCase):
    def _items(self, data):
        return [
            {
                "id": item["id"],
                "title": item["title"],
                "type": item["meta"]["type"],
                "slug": item["meta"]["slug"],
                "keys": sorted(item["meta"].keys()),
            }
            for item in data["items"]
        ]

    # 외부 연동 API: /api/v2/pages/ 응답은 total_count 30이고 항목마다 id · meta · title이 있다
    def test_api_pages(self):
        first = self.get("/api/v2/pages/").json()
        second = self.get("/api/v2/pages/", {"offset": 20}).json()
        self.check(
            "api_pages",
            {
                "total": first["meta"]["total_count"],
                "first_page": self._items(first),
                "first_item_keys": sorted(first["items"][0].keys()),
                "offset20": self._items(second),
            },
        )

    # 외부 연동 API: /api/v2/images/의 total_count가 37이다 / 데이터: 이미지가 그대로다
    def test_api_images(self):
        data = self.get("/api/v2/images/").json()
        self.check("api_images", {"total": data["meta"]["total_count"], "item_keys": sorted(data["items"][0].keys())})

    # 외부 연동 API: /api/v2/documents/는 total_count 0과 빈 items다
    def test_api_documents(self):
        data = self.get("/api/v2/documents/").json()
        self.check("api_documents", {"total": data["meta"]["total_count"], "items": data["items"]})
