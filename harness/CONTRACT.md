# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 올리기의 완료 기준을 올리기 전에 먼저 적은 한 장이다. 「됐다」는 여기 적힌 명령의 출력으로만 말한다.
- 요청: `notes/request.md` · 지킬 기능: `notes/keep.md` · 차이 분석: `notes/gap.md` · 풀 문제: `notes/problems.md`
- 기대값은 옳은 값이 아니라 **지금(2022 원본, 태그 `legacy-start`)이 실제로 낸 결과**다.

## 목표

| 구성 | 지금 | 올린 뒤 |
|---|---|---|
| Python | 3.10.22 | 3.12 |
| Django | 4.0.10 | 6 (6.0 또는 6.1) |
| Wagtail | 2.16.3 | 8.1 |

근거: Wagtail 8.1은 Django 5.2 · 6.0 · 6.1과 Python 3.11 이상을 지원하고, Django 6.0은 Python 3.12 이상이 필요하다(`notes/gap.md` 0절).

## 유지할 기능

`notes/keep.md`의 줄 전부다. 4부에서 줄마다 테스트가 붙는다. 묶음으로 읽으면 다음과 같다.

- 메뉴 · 갤러리 · About · 푸터 · 사이트맵(☰ 모바일 메뉴의 열림은 브라우저에서 사람이 확인)
- 블로그 목록 순서 · 태그 필터 · 글 상세 · 태그 모음
- 빵 목록(쪽 나누기) · 빵 상세(원산지 · 종류)
- 매장 목록 · 매장 상세(영업시간 · 영업 상태 문구 — 시각 고정)
- 검색(결과 · 없음 · 검색어 없음)
- 문의 보내기와 감사 문구
- 외부 연동 API: `/api/v2/pages/`(항목 이름 · 값) · `/api/v2/images/` · `/api/v2/documents/`
- 데이터: 페이지 30개 · 이미지 37개 · 문서 0개

## 완료 기준 — 내가 돌릴 명령과 기대하는 결과

명령은 `bakerydemo` 폴더에서 한 줄에 하나씩 친다(Windows PowerShell). `.venv312`는 올리면서 만든 새 가상환경이다.

| # | 완료 조건 | 명령 | 기대하는 결과 |
|---|---|---|---|
| 1 | 목표 판으로 돈다 | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.x` |
| 1 | 〃 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Wagtail 8.1 · Django 6 |
| 1 | 〃 | `.\.venv312\Scripts\python.exe -m pip check` | 충돌 없음 |
| 1 | 〃 | `.\.venv312\Scripts\python.exe manage.py check` | 오류 없음 |
| 1 | 〃 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | 빠진 마이그레이션 없음 |
| 2 | 유저 기능이 그대로다 | `.\.venv312\Scripts\python.exe manage.py test` | 모두 통과하고 테스트 수가 기준점 때보다 줄지 않았다. 새 서버(8040)에서 1부의 화면이 원본과 같다 |
| 3 | API · 데이터가 그대로다 | 같은 테스트 · `/api/v2/pages/` · `/api/v2/images/` | `total_count` 30 · 37. 올리기 전 백업(`..\bakerydemodb.before`)과 같은 수 |
| 4 | 기준점과 올린 결과가 커밋되어 있다 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고, 남은 변경이 없다 |

- 원본 기록: `legacy-start`(원본 코드) · 기준점 태그(테스트 커밋, 사람이 만든다) · `..\bakerydemodb.before`(올리기 전 DB 백업).
- 「데이터 그대로」는 DB 파일의 해시로 확인하지 않는다. 원본 서버를 돌리기만 해도 파일이 바뀐다(2026-12-08에 직접 확인). 페이지 · 이미지 수와 API 응답으로 확인한다.

## 변경 범위

고칠 파일(올리기 단계에서만):

- `bakerydemo/` 앱 코드: `base/blocks.py` · `base/models.py` · `base/templatetags/navigation_tags.py` · `base/wagtail_hooks.py` · `base/management/commands/load_initial_data.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py` · `urls.py` · `settings/*.py`
- 마이그레이션 파일(`*/migrations/*.py`): `wagtail.core.*` import와 StreamField 정의가 걸린다(`notes/gap.md` G15). 어떻게 다룰지는 올리는 단계에서 사람이 정한다.
- `templates/includes/head.html`: 아이콘 패키지 태그(G17)
- `requirements/*.txt` · `runtime.txt`: 목표 판 범위

고치지 않을 파일:

- `tests/` · `tests/expected/`(기준점 커밋 뒤) · `.venv/`(원본 가상환경) · `bakerydemodb`(실제 DB — 사람이 정해 올린다) · `..\bakerydemodb.before`(백업) · 태그 `legacy-start`와 기준점 태그
- `bakerydemo/static/`(jQuery 1.12.4 · bootstrap.js 3.3.7 · IE8용 스크립트): 이번에는 올리지 않는다(`notes/problems.md` 「올리지 않은 줄」)
- `CLAUDE.md` · `.claude/` · `harness/` · `notes/`의 변경은 사람이 한 것이다

## 하네스 점검 — 구멍 (2026-12-08, 고치지 않고 근거와 막을 규칙만 적는다)

점검한 것: `CLAUDE.md` · `.claude/settings.json` · `.claude/settings.local.json`. 권한 규칙은 읽어서 판단했고, 이 세션에서 실제로 막히는지 실행해 보지는 않았다(추측).

| # | 점검 | 결과 | 근거 | 막을 규칙(제안, 아직 적용 안 함) |
|---|---|---|---|---|
| 1 | 기대값 파일을 고칠 길이 남았나 (명령으로 쓰는 길 포함) | **구멍 있음** | `settings.json`의 `Edit(/tests/expected/**)` deny는 파일 편집 도구만 막는다. 셸 명령(`echo … > tests\expected\…`, `Set-Content`, `git checkout <커밋> -- tests/expected`)은 deny에 없고, `allow`에도 없어 **기본 모드가 물어본다**. 사람이 승인하면 쓰인다 | `Bash(*tests/expected*)` · `PowerShell(*tests\expected*)`를 deny에 더한다(읽기는 Read · Grep 도구로 한다) |
| 2 | 원본 가상환경 `.venv`를 바꿀 길이 남았나 | **구멍 있음** | `Edit(/.venv/**)` deny가 있지만, `-m pip install` · `kituv.py`는 `.venv`에 대해서도 **ask**라 승인하면 설치된다. `Remove-Item .venv` · `rm -rf .venv`는 deny에 없다 | `.venv` 대상 설치를 ask에서 deny로 옮기고, `rm *.venv*` · `Remove-Item *.venv*`를 deny에 더한다(`.venv312`는 그대로 ask) |
| 3 | 실제 DB `bakerydemodb`를 바꿀 길이 남았나 | **구멍 있음** | `Edit(/bakerydemodb)` deny는 편집 도구만 막는다. `manage.py migrate`는 ask라 승인하면 실제 DB가 올라간다. `runserver`로 서버를 돌리기만 해도 DB 파일이 바뀐다(직접 확인) | `migrate`를 실제 DB 대상으로는 사람이 직접 치게 하고(deny), 테스트 DB는 `manage.py test`가 따로 쓴다. 올리기 전 백업(`..\bakerydemodb.before`)을 필수 단계로 적는다(위 완료 기준 3) |
| 4 | 「됐다」를 무엇으로 확인하나 | 있음 | 위 「완료 기준」 표의 명령 출력 | — |
| 5 | 커밋에 셋업 파일이 끼지 않나 | 대체로 안전 | `git add -A --dry-run` 결과가 `.claude/settings.json` · 스킬 넷 · `CLAUDE.md` · `notes/` 넷뿐이다. `.venv*/` · `bakerydemodb` · `.claude/settings.local.json` · `__pycache__` · `bakerydemo/media/images/`는 `.gitignore`가 거른다 | `.claude/plans/`(설정의 `plansDirectory`)는 `.gitignore`에 없어 계획 파일이 생기면 커밋에 낄 수 있다 → `.claude/plans/`를 `.gitignore`에 더한다 |

- 커밋 · 태그 · push는 deny에 들어 있다(`git commit*` · `git tag *` · `git push*` · `git reset --hard*` · `git clean*`). `git tag`(조회)는 allow다.
- **적용함 (2026-12-08)**: #1 `tests/expected` 셸 명령 deny 추가 · #2 `.venv` 설치(`pip` · `kituv.py -p .venv`)와 삭제 deny 추가(`.venv312`는 ask) · #3 `.venv` `migrate` deny 추가, **`.venv312` `migrate`는 ask로 남김**(실제 DB 올리기 단계에서 Claude가 돌려야 해서) 대신 백업 확인을 `CLAUDE.md` 공통 규칙에 필수로 적음 · #5 `.claude/plans/`를 `.gitignore`에 추가.
- 남은 한계: 규칙은 읽어서 판단했다. 실제로 막히는지는 첫 시도에서 확인한다(추측).
