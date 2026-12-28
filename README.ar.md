<p align="center">
  <img src="docs/banner.png" srcset="docs/banner.png 1x, docs/banner@2x.png 2x" alt="raqam من OrcaTech">
</p>

<p align="center">المبالغ بالعربي مع قواعد العدد والمعدود صح: 11 عملة، كسور، سالب، صفر، وكسور عشرية — للفواتير والشيكات والإيصالات</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1F6FA5" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/python-%3E%3D3.10-3776AB?logo=python&logoColor=white" alt="Python 3.10 أو أحدث">
  <img src="https://img.shields.io/badge/tests-72%20passing-2ea44f" alt="72 اختبارًا ناجحًا">
  <img src="https://img.shields.io/badge/coverage-97%25-2ea44f" alt="تغطية 97%">
</p>

<p align="center"><strong>من فريق OrcaTech</strong> · <a href="https://orcatech.online">orcatech.online</a> · <a href="README.md">English</a></p>

# raqam

```bash
pip install raqam
raqam 1234.75 -c EGP
# فقط ألف ومئتان وأربعة وثلاثون جنيهًا وخمسة وسبعون قرشًا لا غير
```

```python
from raqam import tafqeet

tafqeet(1234.75, "EGP").text
tafqeet(2, "EGP").text          # فقط جنيهان لا غير
tafqeet(2000, "EGP").text       # فقط ألفا جنيه لا غير
tafqeet("12.345", "KWD").text   # فقط اثنا عشر دينارًا وثلاثمئة وخمسة وأربعون فلسًا لا غير
```

الناتج `Tafqeet` فيه الجملة والأجزاء (`major` و`minor` و`currency` و`amount`)، فأي قالب يقدر يرتبها بطريقته. و`wrap=False` بيشيل «فقط … لا غير»، و`include_minor=False` بيقرّب للوحدة الكاملة.

<p align="center">
  <img src="docs/amount.png" alt="raqam بيكتب مبلغ واحد بالحروف">
</p>

## القواعد هي المنتج

| المبلغ | raqam | ليه |
| --- | --- | --- |
| 1 | فقط جنيه لا غير | الاسم نفسه بيحمل الواحد |
| 2 | فقط جنيهان لا غير | مثنى |
| 3 | فقط ثلاثة جنيهات لا غير | جمع |
| 11 | فقط أحد عشر جنيهًا لا غير | مفرد منصوب |
| 100 | فقط مئة جنيه لا غير | مفرد تاني فوق 99 |
| 2000 | فقط ألفا جنيه لا غير | ألف مثنى في حالة الإضافة |
| 2005 | فقط ألفان وخمسة جنيهات لا غير | الاسم بيتبع آخر عنصر |
| 0.25 | فقط خمسة وعشرون قرشًا لا غير | كسر بس |
| 1.01 | فقط جنيه وقرش لا غير | واحد من كل نوع بدون رقم |
| 0 | فقط صفر جنيه لا غير | الصفر ليه جملة برضه |

الجدول الكامل في [docs/grammar.md](docs/grammar.md)، وكل سطر فيه اختبار في `tests/test_grammar.py`.

<p align="center">
  <img src="docs/grammar.png" alt="جدول القواعد من الـCLI">
</p>

## 11 عملة

EGP وSAR وAED وKWD وQAR وBHD وOMR وJOD وUSD وEUR وGBP. كل عملة معاها أربع صيغ للوحدة وأربع للكسر، وعدد الكسور في الوحدة (100 للجنيه و1000 للدينار)، فعدد الخانات العشرية الافتراضي بيتبع العملة.

```bash
raqam currencies
raqam 12.345 -c KWD      # ثلاث خانات، لأن الدينار 1000 فلس
```

إضافة عملة تغيير بيانات في `src/raqam/currencies.py`، والاختبارات بتلف على كل العملات فأي صيغة ناقصة بتفشل فورًا.

## سطر الأوامر

```bash
raqam 1234.75 -c EGP
raqam 1234.75 --json
raqam --file amounts.txt
raqam --file - < amounts.txt
raqam currencies
```

أكواد الخروج: `0` تمام، `2` مدخل غلط (عملة غير معروفة، مش رقم، مبلغ ناقص). وأي سطر غلط في ملف بيوقف التشغيل برسالة على stderr بدل ما يطبع جملة غلط حد ينسخها.

## القياس

```
amounts      : 20000 per round, 5 rounds, best round kept
total        : 89.7 ms for 20000 amounts
per call     : 4.5 µs
throughput   : 222,991 amounts per second
spot check   : ok
```

4.5 ميكروثانية للمبلغ معناها إن فاتورة 100 ألف سطر بتقضي أقل من نص ثانية في كتابة الحروف. والسكربت بينتهي بتشيك على جملة معروفة، فأي تغيير يسرّع بالغلط مش هيعدّي.

## بوابة الجودة

```bash
python -m pytest -q --cov=raqam    # 72 اختبارًا، تغطية 97%
python -m mypy --strict src/raqam
python -m ruff check src tests benchmarks
```

الـCI بيشغّل الاختبارات والتغطية وmypy وruff على Python 3.10 و3.11 و3.12، وبعدها بيبني الـwheel وينصّبه ويشغّل الأمر منه. ومفيش أي اعتمادية وقت التشغيل: مكتبة بايثون القياسية بس.

## الحدود

- تحويل الحروف لأرقام (parsing) مش موجود: قراءة المبلغ بالعربي ليها صيغ إملائية محتاجة قواعد لوحدها.
- الأعداد الترتيبية والتواريخ والأرقام الرومانية خارج النطاق.
- القواعد على العرف المصري/الخليجي المستخدم في الشيكات؛ أي صيغة محلية بنك معيّن بيصرّ عليها تتضاف كبيانات عملة تانية، مش كخيار إعدادات.
- القياس على جهاز واحد وإصدار بايثون واحد؛ الأرقام موجودة عشان تتكرر مش عشان تتقارن.

## الرخصة

MIT — راجع [LICENSE](LICENSE).

---

<p align="center"><strong>من فريق OrcaTech</strong> · <a href="https://orcatech.online">orcatech.online</a> · MIT</p>

<p align="center"><a href="docs/mark-dark.svg">العلامة</a> · <a href="docs/mark-light.svg">العلامة (فاتحة)</a> · <a href="docs/icon-512.png">الأيقونة</a> · <a href="docs/social-preview.png">صورة المشاركة</a></p>
