"""기능 고정 테스트의 공통 부품.

- 테스트 DB에 원본 예시 데이터(bakerydemo/base/fixtures/bakerydemo.json)를 싣는다.
- 기대값은 tests/expected/features.json에 있다. 2022 원본이 실제로 낸 값이다(옳은지는 따지지 않는다).
  기대값은 4부 「기능 고정」에서 원본으로 한 번 기록했고, 그 뒤로 고치지 않는다.
- 화면 뒤의 부품이 아니라 유저가 보는 결과(글 · 순서 · 링크 · 건수)로 확인한다.
"""
import json
import os
import tempfile
from datetime import datetime as real_datetime
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_FILE = Path(__file__).resolve().parent / "expected" / "features.json"
RECORD = os.environ.get("RECORD_EXPECTED") == "1"


def squash(text):
    return " ".join(text.split())


def soup_of(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def frozen_now(year, month, day, hour, minute=0):
    """locations.models가 쓰는 datetime.now()만 고정한 가짜 datetime."""
    fixed = real_datetime(year, month, day, hour, minute)

    class FrozenDatetime(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch("bakerydemo.locations.models.datetime", FrozenDatetime)


class FeatureTestCase(TestCase):
    """예시 데이터를 실은 테스트 DB 위에서 화면을 확인하는 테스트의 바탕."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.TemporaryDirectory()
        cls._override = override_settings(MEDIA_ROOT=cls._media.name)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        cls._media.cleanup()

    @classmethod
    def setUpTestData(cls):
        call_command("load_initial_data")

    def get(self, path, data=None, **kwargs):
        return self.client.get(path, data or {}, **kwargs)

    def check(self, key, actual):
        """actual이 원본이 낸 값(expected)과 같은지 본다. RECORD_EXPECTED=1이면 기록만 한다."""
        actual = json.loads(json.dumps(actual, ensure_ascii=False))  # 튜플 → 목록으로 맞춘다
        if RECORD:
            data = json.loads(EXPECTED_FILE.read_text(encoding="utf-8")) if EXPECTED_FILE.exists() else {}
            data[key] = actual
            EXPECTED_FILE.parent.mkdir(parents=True, exist_ok=True)
            EXPECTED_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
            return
        data = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
        self.assertIn(key, data, "기대값에 %s가 없다" % key)
        self.assertEqual(actual, data[key])
