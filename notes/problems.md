# 풀 문제 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

근거는 `notes/gap.md`의 줄 번호(G1 …)다. 올리기를 막는 줄과, `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄만 골랐다.
다섯 문제는 서로 얽혀 있다 — 따로 올릴 수 없고 한 번에 풀어야 한다(P1이 풀려야 P2~P5를 돌려 볼 수 있다).

| 문제 | 무엇이 막나, 무엇이 깨질 수 있나 | 근거 | 완료 상태 | 확인 방법 |
|---|---|---|---|---|
| P1 판 조합 | Python 3.10 · Django 4.0 · Wagtail 2.16에 묶여 있어 목표 판을 설치할 수 없다(막는다) | G1 · G2 · G3 | 새 가상환경 `.venv312`에서 Python 3.12 · Django 6 · Wagtail 8.1이 설치돼 있다. 원본 `.venv`는 그대로다 | `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe -m pip check` |
| P2 코드의 옛 모듈 · 설정 | 5.0 · 6.0에서 없어진 import와 패널(`wagtail.core` · `edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` 등), 코어에서 빠진 `modeladmin`, 옮겨진 검색 `Query`, 설정 `USE_L10N`이 남아 있다(막는다 · 검색 기능이 깨진다) | G9 · G10 · G11 · G12 · G14 | 위 import와 패널이 현행 위치 · 방식으로 바뀌고, `modeladmin`은 외부 패키지로 대체돼 있다 | `.\.venv312\Scripts\python.exe manage.py check` 오류 없음 · `/search/?q=bread`가 원본과 같은 결과 |
| P3 외부 패키지 | 아이콘 패키지 `wagtailfontawesome`(템플릿 태그 포함) · `django-debug-toolbar`(urls에서 무조건 import) · 그 밖의 묶인 패키지가 목표 판에서 돌지 않을 수 있다(서버가 안 뜰 수 있다) | G4 · G5 · G6 · G7 · G17 | 목표 판에서 서버가 뜨고 모든 화면이 열린다. 패키지 충돌이 없다 | `pip check` 충돌 없음 · 서버 시작 후 `/` `/blog/` `/breads/` `/locations/` `/search/` `/contact-us/` `/api/v2/pages/`가 모두 200 |
| P4 마이그레이션 · DB 데이터 | 마이그레이션 파일이 `wagtail.core.*`를 import하고, DB의 StreamField 열이 옛 방식(글자)이다. 올리면 `migrate`가 안 돌거나 본문 · 페이지 데이터가 깨질 수 있다(막는다 · 데이터가 깨질 수 있다) | G13 · G15 · G16 · G21 · G22 | `migrate`가 오류 없이 끝나고, 올린 DB의 페이지 30개 · 이미지 37개 · 문서 0개가 올리기 전과 같다. 본문 · 블로그 · 빵 · 매장 화면이 원본과 같다 | `.\.venv312\Scripts\python.exe manage.py migrate` · `makemigrations --check --dry-run` · `/api/v2/pages/` `total_count` 30 · `/api/v2/images/` 37 · 올리기 전 백업(`..\bakerydemodb.before`)과 비교 |
| P5 화면 · API의 결과가 원본과 같다 | 올린 뒤 유저 기능(`notes/keep.md`)의 값이 달라질 수 있다 — 블로그 순서 · 태그, 빵 · 매장 값, 영업 상태 문구, 검색 결과, 문의 감사 문구, API 항목 이름 · 값. (4부의 테스트가 지키는 문제) | G18 · G23 · G24 · keep.md 전체 | 기능 중심 테스트가 모두 통과하고 테스트 수가 줄지 않았다. 화면이 원본과 같다 | `.\.venv312\Scripts\python.exe manage.py test` · 새 서버에서 1부의 화면 다시 보기 · ☰ 메뉴는 브라우저에서 창을 좁혀 직접 열어 본다 |

## 얽힌 순서 (풀 때 읽는다)

- P1 → P3 → P2 → P4 → P5 순서로 만나게 된다. P1에서 목표 판이 설치돼야 P3의 충돌이 보이고, P3이 풀려야 서버 · 테스트가 돌아 P2 · P4 · P5를 확인할 수 있다.
- P4는 DB를 건드리므로 실제 DB(`bakerydemodb`)를 올리기 전에 반드시 백업한다. 먼저 테스트 DB에서 끝나는지 본다.
- 한 번에 올리다 실패가 많아 원인을 가릴 수 없으면 기준점으로 돌아가 판을 나눠 올린다(순서는 Wagtail 지원 표로 정한다).

## 올리지 않은 줄 (이유)

| 줄 | 이유 |
|---|---|
| G8 배포용 `elasticsearch==5.5.3` | 개발 서버는 DB 검색을 쓴다(`settings/base.py:181`). 완료 조건의 「유저 기능 · API · 데이터」에 걸리지 않는다. 배포 설정은 이번 범위 밖 |
| G19 jQuery 1.12.4 · bootstrap.js 3.3.7(☰ 메뉴) | 정적 파일이라 Wagtail · Django 판을 올려도 그대로 쓰인다. ☰ 메뉴가 열리는지는 P5의 확인(브라우저)으로 지킨다. 새 JS로 바꾸는 것은 완료 조건에 없다 — 원하면 별도 요청으로 한다 |
| G20 IE8용 `html5shiv` · `respond` | 판 올리기와 무관하고 동작에 영향이 없는 것으로 보인다(추측) |
| G24 API v2의 지원 줄임 안내 | 올린 뒤 응답 항목이 그대로인지는 P5의 테스트가 지킨다. 안내 자체는 이번에 고칠 것이 없다 |
