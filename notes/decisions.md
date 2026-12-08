# 올리면서 내가 판단한 것

- 대상: Wagtail 2.16.3 → 8.1.1, Django 4.0.10 → 6.1.4, Python 3.10 → 3.12.16 (새 가상환경 `.venv312`)
- `wagtail.core` → `wagtail`, `edit_handlers`의 `StreamFieldPanel`/`ImageChooserPanel`/`PageChooserPanel`/`SnippetChooserPanel` → `FieldPanel`, `wagtail.admin.panels`로 이동. 옛 마이그레이션의 모듈 경로도 같이 바꿈(모델 상태는 그대로).
- `modeladmin`은 Wagtail 6에서 빠져 `wagtail-modeladmin`(`wagtail_modeladmin`)으로 바꿈.
- `Query`는 `wagtail.contrib.search_promotions.models`로 이동. 예시 데이터의 `wagtailsearch.query(dailyhits)` 모델 이름도 `wagtailsearchpromotions.*`로 맞춤.
- 예시 데이터(`base/fixtures/bakerydemo.json`) 두 군데 형식 변경: 그룹 권한 `permission_type` → `permission`(`add_page` 등), 페이지에 `locale: 1` 추가. 실제 DB(`bakerydemodb`)는 건드리지 않았다.
- `wagtailfontawesome`은 Wagtail 8과 맞지 않아 빼고, 아이콘은 Font Awesome 4.7 CDN 링크로 대체(화면 아이콘 그대로). 외부 CDN을 쓰는 점은 나중에 정리할 것.
- `debug_toolbar` URL은 `settings.DEBUG`일 때만 연결(무조건 import하던 것 제거).
- `USE_L10N` 삭제(Django 5에서 제거됨). 새로 필요한 마이그레이션 둘(`base 0007` 폼 필드 옵션, `blog 0004` 태그 FK)을 만들었다.
- 검색 백엔드는 `wagtail.search.backends.database` 그대로 둠. `...database.fallback`을 써 보니 검색 결과가 더 달라져서 되돌렸다.

## 남은 차이 (테스트 2개 실패 — 테스트와 기대값은 고치지 않았다)
- `SearchTests.test_search_bread`: 기대값에 `Bread Bagel`이 있는데 새 판에는 없다.
- `SearchTests.test_search_baking`: 기대값에 `Bread Bammy`가 있는데 새 판에는 없다.
- 두 빵의 `body`가 비어 있고(`[]`) 검색 필드는 `title` + `body`뿐이라, 새 판의 결과가 규칙상 맞아 보인다. 원본 2.16 색인이 낸 결과로 보이나 원인은 확인하지 못했다(추측).
- 사람이 정할 것: 이 두 검색 결과를 원본과 똑같이 맞출지, 새 결과를 받아들일지.

## 하지 않은 것
- 실제 DB(`bakerydemodb`) 올리기(`migrate`)와 올린 뒤 API 건수 확인: 시간이 없어 하지 않았다. 테스트 DB에서는 페이지 30 · 이미지 37, 이 건수는 통과한다.
- 정적 JS(jQuery 1.12.4 · bootstrap.js 3.3.7)는 올리지 않았다.
- ☰ 메뉴가 실제로 열리는 동작은 브라우저로 확인하지 못했다.
