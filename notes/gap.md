# 차이 분석 — 2022 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)에서 Wagtail 8.1 · Django 6 · Python 3.12까지

아직 아무것도 고치거나 설치하지 않았다. 근거는 (가) 저장소 코드의 파일:줄, (나) 설치된 판 목록(`py -3.12 ..\setup\kituv.py pip list -p .venv`), (다) 공식 문서 검색 결과다.
공식 문서에서 직접 확인하지 못한 줄은 「추측」으로 적었다.

## 0. 목표 판이 요구하는 것 (공식 문서)

| 항목 | 내용 | 근거 |
|---|---|---|
| Wagtail 8.1이 지원하는 Django · Python | Django 5.2 · 6.0 · 6.1, Python 3.11 ~ 3.15. Python 3.10 지원은 끝났다 | [Wagtail 8.1 release notes](https://docs.wagtail.org/en/latest/releases/8.1.html) · [Upgrading Wagtail](https://docs.wagtail.org/en/latest/releases/upgrading.html) |
| Django 6.0이 요구하는 Python | 3.12 이상 (3.12 · 3.13 · 3.14) | [Django 6.0 release notes](https://docs.djangoproject.com/en/6.1/releases/6.0/) |
| 판을 올리는 권장 순서 | 현재 판의 지원 중단 경고를 먼저 해결하고, Django · Python 올리기는 Wagtail 올리기와 따로 한다 | [Upgrading Wagtail](https://docs.wagtail.org/en/latest/releases/upgrading.html) |

→ 지금 판(Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3)은 세 가지 모두 목표 범위 밖이다. 하나만 먼저 올릴 수 없고, 한 번에 올려야 한다(교안 1부의 사슬).

## 1. 올리기를 막는 것 · 깨질 수 있는 것

### 패키지

| # | 문제 | 근거 | 확인 |
|---|---|---|---|
| G1 | Python 3.10으로는 Wagtail 8.1을 못 올린다. Wagtail 8.1은 3.11 이상, Django 6은 3.12 이상이다 | `runtime.txt:1` `python-3.10.2` · 설치된 `.venv`는 Python 3.10.22 · 0절의 공식 문서 | 공식 문서 |
| G2 | `requirements/base.txt`가 Django를 4.0대에, Wagtail을 2.16대에 묶었다. Django 4.0은 Wagtail 5.0부터 지원이 끝났다 | `requirements/base.txt:1` `Django>=4.0,<4.1` · `:3` `wagtail>=2.16,<2.17` | 교안 1부(Wagtail 5.0부터 Django 4.0 미지원)는 설치 목록 기준. 공식 표로는 목표 판만 확인 |
| G3 | Pillow 9.5.0에는 Python 3.12용 설치 파일이 없고, Wagtail 2.16이 Pillow를 10 아래로 묶고 있다 | 설치된 `pillow 9.5.0` · 교안 1부 「묶인 의존성」 | 교안 · 설치 목록 (공식 문서는 못 봄) |
| G4 | `wagtailfontawesome`(1.1.4 설치)은 FontAwesome 4.7 아이콘 글꼴 패키지다. PyPI 최신 1.2.1(2020-01)이고, 새 Wagtail 지원 표시가 없다. 이후 이어받은 패키지는 `wagtail-font-awesome-svg`(최신 2.0, Wagtail 5 · 6 · 7 표시, 8은 없음) | 설치된 `wagtailfontawesome 1.1.4` · `settings/base.py:65` · `templates/includes/head.html:30-31` `{% load wagtailfontawesome %}` `{% fontawesome_css %}` | 검색 결과(PyPI). Wagtail 8.1 호환은 확인 못 함 → 추측 |
| G5 | `django-debug-toolbar 3.8.1`이 `urls.py`에서 무조건 import되고 미들웨어에 들어 있어, Django 6에서 돌지 않으면 서버가 안 뜬다 | `urls.py:5` `import debug_toolbar` · `urls.py:24` `path('__debug__/', …)` · `settings/base.py:66,78` | Django 6 지원 판은 확인 못 함 → 추측 |
| G6 | 나머지 묶인 패키지(`django-modelcluster 5.3` · `django-taggit 2.1.0` · `django-treebeard 4.7.1` · `django-filter 21.1` · `djangorestframework 3.15.1` · `willow 1.4.1` · `draftjs-exporter 2.1.7` · `beautifulsoup4 4.9.3`)가 Django 6 · Python 3.12에서 되는지 | 설치된 판 목록 | 확인 못 함 → 추측. Wagtail 8.1이 요구하는 판 범위가 설치 때 정해진다 |
| G7 | 2022 설치 목록은 `setuptools 81.0.0`을 붙여야 서버가 뜬다 | `setup/lock-2022.txt:2-3` 주석 | 이유는 교안의 「H0 진단」 몫. 새 가상환경에서 같은 문제가 있는지 확인해야 함 → 추측 |
| G8 | 배포용 요구 사항 `elasticsearch==5.5.3`(`production.txt`)은 Wagtail 6.0에서 Elasticsearch 5 · 6 지원이 끝나 못 쓴다 | `requirements/production.txt:2` · `settings/production.py:54` `elasticsearch5` | 공식 문서([6.0 release notes](https://docs.wagtail.org/en/v6.0/releases/6.0.html)). 개발 서버는 DB 검색을 써서 영향 없음(`settings/base.py:181`) |

### 코드

| # | 문제 | 근거 | 확인 |
|---|---|---|---|
| G9 | `wagtail.core`가 5.0에서 없어졌다. 이 저장소 전체가 `wagtail.core.*`를 import한다 | `base/blocks.py:3` · `base/models.py:16,17` · `base/templatetags/navigation_tags.py:3` · `blog/models.py:14,15` · `breads/models.py:10,11` · `locations/models.py:9,11` · `search/views.py:5` · `urls.py:9` · `management/commands/load_initial_data.py:8` · 설정 `settings/base.py:60` `'wagtail.core'` | 공식 문서([5.0 release notes](https://docs.wagtail.org/en/stable/releases/5.0.html)) |
| G10 | `wagtail.admin.edit_handlers`가 5.0에서 없어졌고, `StreamFieldPanel` · `ImageChooserPanel` · `DocumentChooserPanel` · `SnippetChooserPanel` 등 전용 패널 클래스도 없어졌다 | `base/models.py:8-14,19,60,129-130,253-277,320-321,356-357` · `blog/models.py:13,16,18,82-83,156` · `breads/models.py:7-8,14,127-128,174` · `locations/models.py:10,13,123,169-170` | 공식 문서(5.0 release notes) |
| G11 | `wagtail.contrib.modeladmin`이 6.0에서 코어에서 빠졌다(외부 패키지 `wagtail-modeladmin`으로 이동) | `base/wagtail_hooks.py:1` · `settings/base.py:57` | 공식 문서([6.0 release notes](https://docs.wagtail.org/en/v6.0/releases/6.0.html)) |
| G12 | `Query` 모델이 6.0에서 `wagtail.contrib.search_promotions`로 옮겨졌다. 검색 화면이 옛 위치에서 가져온다 | `search/views.py:6` `from wagtail.search.models import Query` · `:34-37` `Query.get` · `add_hit` | 공식 문서(6.0 release notes) |
| G13 | `StreamField`는 5.0에서 `use_json_field=True`가 필요했고 6.0부터는 항상 JSON을 쓴다(인자는 무효). 이 저장소의 StreamField 정의에는 인자가 없다 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` | 공식 문서(5.0 · 6.0 release notes). 어떤 순서로 올려야 하는지는 4부에서 확인 |
| G14 | 설정에서 `USE_L10N`이 아직 있다. Django 5.0에서 없어졌다고 기억하지만 확인 못 했다 | `settings/base.py:152` | 추측 |
| G15 | 앱 마이그레이션 파일이 `wagtail.core.*`를 import한다. 코드만 고치면 마이그레이션이 못 돈다 | `base/migrations/0001_initial.py`(16곳) · `0002_auto_20170329_0055.py`(6곳) · `blog/migrations/0001_initial.py`(8곳) · `breads/migrations/0001_initial.py`(7곳) · `locations/migrations/0001_initial.py`(7곳) 등 | 줄 수는 코드 검색. `wagtail.core` 제거는 공식 문서. 마이그레이션도 고쳐야 하는지는 추측 |
| G16 | 새 판에 맞춰 만들어야 할 마이그레이션이 생길 수 있다(`makemigrations --check`로 확인) | 4부에서 확인 | 추측 |

### 템플릿

| # | 문제 | 근거 | 확인 |
|---|---|---|---|
| G17 | 템플릿 태그 `{% load wagtailfontawesome %}` · `{% fontawesome_css %}`가 G4의 패키지에 달려 있다 | `templates/includes/head.html:30-31` | 코드 확인. 새 패키지에서도 같은 태그가 있는지는 추측 |
| G18 | `{% image … as image %}` · `{% pageurl %}` · `wagtailcore_tags` 같은 태그를 많이 쓴다. 이름이 그대로인지 | `templates/blog/blog_index_page.html:2,28,30` 외 | 확인 못 함 → 추측 |

### 프런트

| # | 문제 | 근거 | 확인 |
|---|---|---|---|
| G19 | ☰ 모바일 메뉴 접기가 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다 | `templates/base.html:42-43` · `templates/includes/header.html:8` `data-toggle="collapse"` | 코드 확인. 서버 응답에서 두 스크립트 태그가 나오는 것도 직접 봤다 |
| G20 | IE8용 `html5shiv` · `respond`와 Bootstrap 3 CSS | `templates/includes/head.html:27,46-47` | 코드 확인. 올려도 동작에는 영향이 없을 가능성 → 추측 |

### 데이터

| # | 문제 | 근거 | 확인 |
|---|---|---|---|
| G21 | DB의 StreamField 열은 2.16의 방식(글자)으로 저장돼 있다. 새 판은 JSON 열을 쓰므로 DB 구조와 데이터 변환이 필요하다 | G13 · 6.0 release notes | 공식 문서. 변환이 마이그레이션으로 자동인지는 추측 |
| G22 | 기준 데이터: 페이지 30개 · 이미지 37개 · 문서 0개. 올린 뒤에도 같아야 한다 | `/api/v2/pages/` `total_count` 30 · `/api/v2/images/` 37 · `/api/v2/documents/` 0 (서버에서 직접 읽음) | 직접 확인 |
| G23 | `TIME_ZONE = 'UTC'` · `USE_TZ = True`. 매장의 영업 상태 문구가 시각에 따라 바뀐다 | `settings/base.py:148,154` · `locations/models.py:185` `is_open` | 코드 확인. 새 판에서 같은지는 테스트에서 시각을 고정해 확인 |
| G24 | 외부 연동 API v2는 8.1 release notes에 다음 판에서 쓰임이 줄 것이라는 안내가 있다 | [8.1 release notes](https://docs.wagtail.org/en/latest/releases/8.1.html) | 검색 결과 요약. 이번 올리기에서 응답 모양이 바뀌는지는 확인 못 함 → 추측 |

## 2. 내 체크리스트(`notes/keep.md`)의 기능마다 본 위험

| 기능 | 위험 | 관련 줄 |
|---|---|---|
| 메뉴(여섯 화면) | 낮음. 라우팅은 Wagtail 페이지 트리로 정한다. 올린 뒤 주소 30개가 그대로인지 사이트맵으로 확인할 수 있다 | G9 · G22 |
| ☰ 모바일 메뉴 | 높음. 지원이 끝난 jQuery와 bootstrap.js에 기댄다. 올려도 동작은 같을 수 있지만 테스트로는 마크업만 확인 가능 | G19 |
| 블로그 목록 순서 · 태그 | 중간. 태그는 `RoutablePageMixin`과 `django-taggit` · `django-modelcluster`에 기댄다 | `blog/models.py:12,133-213` · G6 |
| 빵 · 매장 | 중간. StreamField와 이미지 템플릿 태그를 쓴다 | G13 · G18 · G21 |
| 매장 영업 상태 문구 | 중간. 시각 · 시간대에 달려 있다 | G23 |
| 검색 | 높음. `Query` 모델의 위치가 바뀌었다 | G12 |
| 문의 | 중간. `AbstractEmailForm`과 `FormPage` | `base/models.py:18,330-367` · 확인 못 함 → 추측 |
| 외부 연동 API | 중간. 응답 모양이 그대로인지 테스트로 지켜야 한다 | G24 · G22 |
| 데이터(페이지 30 · 이미지 37) | 높음. StreamField 저장 방식이 바뀐다 | G21 · G22 |
| 갤러리 · About · 푸터 · 사이트맵 | 낮음~중간. 이미지와 StreamField에 기댄다 | G13 · G18 |

## 3. 먼저 확인하면 좋은 것 (아직 안 한 것)

- `pip install`로 목표 판 조합이 실제로 풀리는지(`.venv312`에서 확인). G4 · G5 · G6의 「추측」이 여기서 풀린다.
- `wagtail updatemodulepaths`가 이 저장소의 `wagtail.core` import를 마이그레이션 파일까지 바꾸는지(교안 낯선 말 「codemod」). 문서로 확인하지 못했다.
