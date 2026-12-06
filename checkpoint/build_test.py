# -*- coding: utf-8 -*-
"""بناء نسخة تجريبية من مصدر التطبيق الحقيقي (index.html) للتجربة الآمنة.

لا يحتوي هذا الملف على أي مفاتيح. بيقرأ الـref والمفتاح العام من المصدر نفسه،
وبياخد بيانات مشروع التجربة من متغيرات البيئة:
  TEST_REF   ref مشروع التجربة على Supabase
  TEST_KEY   المفتاح العام (publishable) لمشروع التجربة
  TEST_EMAIL ايميل حساب المالك في مشروع التجربة (اختياري، بيستبدل ايميل المزامنة)
  TEST_VER   رابط نسخة التجربة لملف ver.json (اختياري)

الاستخدام:
  SRC=./index.html OUT=/tmp/cashier-test/index.html \
  TEST_REF=... TEST_KEY=... python3 build_test.py

بيَرفض البناء لو المصدر مش بيشاور على مشروع الإنتاج، أو لو الناتج فيه أي أثر للإنتاج.
"""
import os, re, sys

SRC = os.environ.get('SRC', './index.html')
OUT = os.environ.get('OUT', '/tmp/cashier-test/index.html')
SHIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shim.html')

def die(m):
    print("BUILD REFUSED: " + m)
    sys.exit(1)

src = open(SRC, encoding='utf-8').read()
shim = open(SHIM, encoding='utf-8').read()
if 'TEST:' not in shim or '__gogoTestWrapped' not in shim:
    die("shim ناقص")

m_ref = re.search(r'https://([a-z]{20})\.supabase\.co', src)
m_key = re.search(r'sb_publishable_[A-Za-z0-9_]+', src)
if not m_ref or not m_key:
    die("مش لاقي ref/مفتاح الإنتاج في المصدر (اتأكد إنك بتبني من ملف اللايف)")
live_ref, live_key = m_ref.group(1), m_key.group(0)

test_ref = os.environ.get('TEST_REF', '').strip()
test_key = os.environ.get('TEST_KEY', '').strip()
if not test_ref or not test_key:
    die("TEST_REF / TEST_KEY مش موجودين في البيئة")
if test_ref == live_ref:
    die("TEST_REF هو نفسه ref الإنتاج")

out = src.replace(live_ref, test_ref).replace(live_key, test_key)

test_email = os.environ.get('TEST_EMAIL', '').strip()
if test_email:
    out = out.replace('shop@jojotrends.app', test_email)

test_ver = os.environ.get('TEST_VER', '').strip()
if test_ver:
    out = out.replace('gogo-trends-shop.github.io/get/ver.json', test_ver)

if '<head>' not in out:
    die("مفيش head")
out = out.replace('<head>', '<head>' + shim, 1)

if test_ref not in out or live_ref in out or live_key in out:
    die("استبدال ناقص")
open(OUT, 'w', encoding='utf-8').write(out)
print("BUILD OK: %d bytes | live_ref=%d test_ref=%d shim=%d" % (len(out.encode()), out.count(live_ref), out.count(test_ref), out.count('__gogoTestWrapped')))
