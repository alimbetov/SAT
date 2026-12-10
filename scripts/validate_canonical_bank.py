#!/usr/bin/env python3
"""Validate connected candidate banks; not a semantic or pedagogical qualification."""
import json
import re
import unicodedata
from fractions import Fraction as F
from math import gcd, lcm, isqrt
from statistics import mean, median
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "practice/question_bank"
LANGS = ("kk", "ru", "en")

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def nonempty(x):
    return isinstance(x, str) and bool(x.strip())

def localized(x):
    return isinstance(x, dict) and all(nonempty(x.get(l)) for l in LANGS)


# Reference arithmetic transcribed from the reviewed questions, not from stored answers.
# Stem snapshots bind the reference calculations to the reviewed inputs in all locales.
FOUNDATION_STEMS = [
  [
    "R13-FM-001",
    {
      "kk": "3/4 + 1/8",
      "ru": "3/4 + 1/8",
      "en": "3/4 + 1/8"
    },
    {
      "ru": "Вычисли 2/3 + 1/6.",
      "kk": "2/3 + 1/6 мәнін есепте.",
      "en": "Calculate 2/3 + 1/6."
    }
  ],
  [
    "R13-FM-002",
    {
      "kk": "5/6 − 1/4",
      "ru": "5/6 − 1/4",
      "en": "5/6 − 1/4"
    },
    {
      "ru": "Вычисли 7/8 − 1/6.",
      "kk": "7/8 − 1/6 мәнін есепте.",
      "en": "Calculate 7/8 − 1/6."
    }
  ],
  [
    "R13-FM-003",
    {
      "kk": "2/3 · 9/10",
      "ru": "2/3 · 9/10",
      "en": "2/3 · 9/10"
    },
    {
      "ru": "Вычисли 3/4 · 8/9.",
      "kk": "3/4 · 8/9 мәнін есепте.",
      "en": "Calculate 3/4 · 8/9."
    }
  ],
  [
    "R13-FM-004",
    {
      "kk": "3/5 ÷ 9/10",
      "ru": "3/5 ÷ 9/10",
      "en": "3/5 ÷ 9/10"
    },
    {
      "ru": "Вычисли 4/7 ÷ 2/3.",
      "kk": "4/7 ÷ 2/3 мәнін есепте.",
      "en": "Calculate 4/7 ÷ 2/3."
    }
  ],
  [
    "R13-FM-005",
    {
      "kk": "24 санының 5/8 бөлігі",
      "ru": "5/8 от 24",
      "en": "5/8 of 24"
    },
    {
      "ru": "Найди 3/7 от 42.",
      "kk": "42 санының 3/7 бөлігін тап.",
      "en": "Find 3/7 of 42."
    }
  ],
  [
    "R13-FM-006",
    {
      "kk": "4.8 + 0.75",
      "ru": "4.8 + 0.75",
      "en": "4.8 + 0.75"
    },
    {
      "ru": "Вычисли 6,7+0,48.",
      "kk": "6,7+0,48 мәнін есепте.",
      "en": "Calculate 6.7+0.48."
    }
  ],
  [
    "R13-FM-007",
    {
      "kk": "2.4 · 0.35",
      "ru": "2.4 · 0.35",
      "en": "2.4 · 0.35"
    },
    {
      "ru": "Вычисли 1,6·0,25.",
      "kk": "1,6·0,25 мәнін есепте.",
      "en": "Calculate 1.6·0.25."
    }
  ],
  [
    "R13-FM-008",
    {
      "kk": "7.2 ÷ 0.6",
      "ru": "7.2 ÷ 0.6",
      "en": "7.2 ÷ 0.6"
    },
    {
      "ru": "Вычисли 8,4÷0,7.",
      "kk": "8,4÷0,7 мәнін есепте.",
      "en": "Calculate 8.4÷0.7."
    }
  ],
  [
    "R13-FM-009",
    {
      "kk": "−7 + 12 − 9",
      "ru": "−7 + 12 − 9",
      "en": "−7 + 12 − 9"
    },
    {
      "ru": "Вычисли −8+13−10.",
      "kk": "−8+13−10 мәнін есепте.",
      "en": "Evaluate −8+13−10."
    }
  ],
  [
    "R13-FM-010",
    {
      "kk": "−4(3 − 8)",
      "ru": "−4(3 − 8)",
      "en": "−4(3 − 8)"
    },
    {
      "ru": "Вычисли −3(2−9).",
      "kk": "−3(2−9) мәнін есепте.",
      "en": "Evaluate −3(2−9)."
    }
  ],
  [
    "R13-FM-011",
    {
      "kk": "18 − 2(3 + 4)",
      "ru": "18 − 2(3 + 4)",
      "en": "18 − 2(3 + 4)"
    },
    {
      "ru": "Вычисли 25−3(2+5).",
      "kk": "25−3(2+5) мәнін есепте.",
      "en": "Evaluate 25−3(2+5)."
    }
  ],
  [
    "R13-FM-012",
    {
      "kk": "18 және 24 сандарының ең үлкен ортақ бөлгіші",
      "ru": "НОД чисел 18 и 24",
      "en": "Greatest common divisor of 18 and 24"
    },
    {
      "ru": "Найди НОД 28 и 42.",
      "kk": "28 және 42 сандарының ЕҮОБ-ын тап.",
      "en": "Find the GCD of 28 and 42."
    }
  ],
  [
    "R13-FM-013",
    {
      "kk": "6 және 14 сандарының ең кіші ортақ еселігі",
      "ru": "НОК чисел 6 и 14",
      "en": "Least common multiple of 6 and 14"
    },
    {
      "ru": "Найди НОК 8 и 12.",
      "kk": "8 және 12 сандарының ЕКОЕ-ін тап.",
      "en": "Find the LCM of 8 and 12."
    }
  ],
  [
    "R13-FM-014",
    {
      "kk": "28:42 қатынасын қысқартыңыз",
      "ru": "Сократите отношение 28:42",
      "en": "Simplify the ratio 28:42"
    },
    {
      "ru": "Сократи отношение 36:54.",
      "kk": "36:54 қатынасын қысқарт.",
      "en": "Simplify 36:54."
    }
  ],
  [
    "R13-FM-015",
    {
      "kk": "45 шар 2:3 қатынасында бөлінді. Кіші топта неше шар бар?",
      "ru": "45 шаров разделили в отношении 2:3. Сколько в меньшей группе?",
      "en": "45 balls are split in a 2:3 ratio. How many are in the smaller group?"
    },
    {
      "ru": "Раздели 56 в отношении 3:4. Найди меньшую часть.",
      "kk": "56-ны 3:4 қатынасында бөл. Кіші бөлігін тап.",
      "en": "Split 56 in a 3:4 ratio. Find the smaller part."
    }
  ],
  [
    "R13-FM-016",
    {
      "kk": "3 дәптер 900 теңге тұрады. Бір дәптердің бағасы өзгермесе, 7 дәптер қанша тұрады?",
      "ru": "3 тетради стоят 900 тенге. Сколько стоят 7 тетрадей при той же цене за одну?",
      "en": "3 notebooks cost 900 tenge. What do 7 cost at the same unit price?"
    },
    {
      "ru": "4 ручки стоят 600 тенге. Сколько стоят 9?",
      "kk": "4 қалам 600 теңге тұрады. 9 қалам қанша тұрады?",
      "en": "Four pens cost 600 tenge. What do nine cost?"
    }
  ],
  [
    "R13-FM-017",
    {
      "kk": "Велосипедші 2,5 сағатта 30 км жүрді. Орташа жылдамдығы қандай (км/сағ)?",
      "ru": "Велосипедист проехал 30 км за 2,5 часа. Средняя скорость (км/ч)?",
      "en": "A cyclist travels 30 km in 2.5 hours. Average speed in km/h?"
    },
    {
      "ru": "Найди среднюю скорость для 42 км за 3,5 часа.",
      "kk": "3,5 сағатта 42 км үшін орташа жылдамдықты тап.",
      "en": "Find average speed for 42 km in 3.5 hours."
    }
  ],
  [
    "R13-FM-018",
    {
      "kk": "240 санының 15%-ын табыңыз",
      "ru": "Найдите 15% от 240",
      "en": "Find 15% of 240"
    },
    {
      "ru": "Найди 35% от 160.",
      "kk": "160 санының 35%-ын тап.",
      "en": "Find 35% of 160."
    }
  ],
  [
    "R13-FM-019",
    {
      "kk": "8000 теңгелік затқа 25% жеңілдік берілді. Жаңа бағасы қандай?",
      "ru": "Товар за 8000 тенге уценили на 25%. Новая цена?",
      "en": "An 8000-tenge item is discounted by 25%. New price?"
    },
    {
      "ru": "Товар за 12000 тенге уценили на 30%. Найди новую цену.",
      "kk": "12000 теңгелік тауар 30%-ға арзандады. Жаңа бағасын тап.",
      "en": "A 12000-tenge item is discounted by 30%. Find the new price."
    }
  ],
  [
    "R13-FM-020",
    {
      "kk": "Баға 500-ден 650-ге өсті. Неше пайызға өсті?",
      "ru": "Цена выросла с 500 до 650. На сколько процентов?",
      "en": "A price rises from 500 to 650. By what percent?"
    },
    {
      "ru": "Цена выросла с 800 до 1000. На сколько процентов?",
      "kk": "Баға 800-ден 1000-ға өсті. Неше пайызға?",
      "en": "Price rises from 800 to 1000. By what percentage?"
    }
  ],
  [
    "R13-FM-021",
    {
      "kk": "20% жеңілдіктен кейін баға 4800 теңге. Бастапқы баға қандай?",
      "ru": "После скидки 20% цена 4800 тенге. Исходная цена?",
      "en": "After a 20% discount, the price is 4800 tenge. Original price?"
    },
    {
      "ru": "После скидки 30% цена 7000 тенге. Исходная цена?",
      "kk": "30% жеңілдіктен кейін баға 7000 теңге. Бастапқы баға?",
      "en": "After 30% off, the price is 7000 tenge. Original price?"
    }
  ],
  [
    "R13-FM-022",
    {
      "kk": "x + 13 = 31",
      "ru": "x + 13 = 31",
      "en": "x + 13 = 31"
    },
    {
      "ru": "Реши x+17=42.",
      "kk": "x+17=42 теңдеуін шеш.",
      "en": "Solve x+17=42."
    }
  ],
  [
    "R13-FM-023",
    {
      "kk": "5x − 7 = 28",
      "ru": "5x − 7 = 28",
      "en": "5x − 7 = 28"
    },
    {
      "ru": "Реши 6x−4=38.",
      "kk": "6x−4=38 теңдеуін шеш.",
      "en": "Solve 6x−4=38."
    }
  ],
  [
    "R13-FM-024",
    {
      "kk": "3(x + 4) = 27",
      "ru": "3(x + 4) = 27",
      "en": "3(x + 4) = 27"
    },
    {
      "ru": "Реши 4(x+2)=36.",
      "kk": "4(x+2)=36 теңдеуін шеш.",
      "en": "Solve 4(x+2)=36."
    }
  ],
  [
    "R13-FM-025",
    {
      "kk": "7x + 2 = 4x + 20",
      "ru": "7x + 2 = 4x + 20",
      "en": "7x + 2 = 4x + 20"
    },
    {
      "ru": "Реши 8x+1=5x+16.",
      "kk": "8x+1=5x+16 теңдеуін шеш.",
      "en": "Solve 8x+1=5x+16."
    }
  ],
  [
    "R13-FM-026",
    {
      "kk": "4a + 3 − 2a + 5 өрнегін ықшамдаңыз",
      "ru": "Упростите 4a + 3 − 2a + 5",
      "en": "Simplify 4a + 3 − 2a + 5"
    },
    {
      "ru": "Упрости 9b+2−4b+6.",
      "kk": "9b+2−4b+6 өрнегін ықшамда.",
      "en": "Simplify 9b+2−4b+6."
    }
  ],
  [
    "R13-FM-027",
    {
      "kk": "a=−2 болғанда 3a²−a мәнін табыңыз",
      "ru": "Найдите 3a²−a при a=−2",
      "en": "Evaluate 3a²−a when a=−2"
    },
    {
      "ru": "Вычисли 2b²−b при b=−3.",
      "kk": "b=−3 кезінде 2b²−b мәнін есепте.",
      "en": "Evaluate 2b²−b at b=−3."
    }
  ],
  [
    "R13-FM-028",
    {
      "kk": "Тіктөртбұрыштың периметрі 34 см, ұзындығы 11 см. Ені қандай?",
      "ru": "Периметр прямоугольника 34 см, длина 11 см. Ширина?",
      "en": "A rectangle has perimeter 34 cm and length 11 cm. Width?"
    },
    {
      "ru": "Периметр 50 см, длина 16 см. Найди ширину в см.",
      "kk": "Периметр 50 см, ұзындық 16 см. Енін см-мен тап.",
      "en": "Perimeter 50 cm, length 16 cm. Find width in cm."
    }
  ],
  [
    "R13-FM-029",
    {
      "kk": "Үшбұрыштың табаны 12 см, оған перпендикуляр биіктігі 7 см. Ауданы қандай?",
      "ru": "Основание треугольника 12 см, перпендикулярная к нему высота 7 см. Площадь?",
      "en": "A triangle has base 12 cm and perpendicular height 7 cm. Area?"
    },
    {
      "ru": "Основание 9 см, высота 8 см. Найди площадь в см².",
      "kk": "Табан 9 см, биіктік 8 см. Ауданды см²-мен тап.",
      "en": "Base 9 cm, height 8 cm. Find area in cm²."
    }
  ],
  [
    "R13-FM-030",
    {
      "kk": "Үшбұрыштың екі бұрышы 48° және 67°. Үшінші бұрыш қандай?",
      "ru": "Два угла треугольника 48° и 67°. Третий угол?",
      "en": "Two triangle angles are 48° and 67°. Find the third."
    },
    {
      "ru": "Два угла 35° и 85°. Найди третий.",
      "kk": "Екі бұрыш 35° және 85°. Үшіншісін тап.",
      "en": "Two angles are 35° and 85°. Find the third."
    }
  ],
  [
    "R13-FM-031",
    {
      "kk": "Қыры 4 см текшенің көлемі қандай?",
      "ru": "Объём куба с ребром 4 см?",
      "en": "Volume of a cube with edge 4 cm?"
    },
    {
      "ru": "Найди объём куба с ребром 5 см в см³.",
      "kk": "Қыры 5 см текшенің көлемін см³-пен тап.",
      "en": "Find the volume of a cube of edge 5 cm in cm³."
    }
  ],
  [
    "R13-FM-032",
    {
      "kk": "8×6 см тіктөртбұрыштан 2×3 см тікбұрыш қиылды. Қалған аудан қандай?",
      "ru": "Из прямоугольника 8×6 см вырезали прямоугольник 2×3 см. Оставшаяся площадь?",
      "en": "A 2×3 cm rectangle is cut out of an 8×6 cm rectangle. Remaining area?"
    },
    {
      "ru": "Из прямоугольника 10×7 см вырезали 3×4 см. Найди остаток в см².",
      "kk": "10×7 см тіктөртбұрыштан 3×4 см бөлік қиылды. Қалған ауданды см²-пен тап.",
      "en": "A 3×4 cm rectangle is removed from a 10×7 cm rectangle. Find remaining area in cm²."
    }
  ],
  [
    "R13-FM-033",
    {
      "kk": "(−3, 4) нүктесі қай ширекте орналасқан?",
      "ru": "В какой четверти находится точка (−3, 4)?",
      "en": "In which quadrant is (−3, 4)?"
    },
    {
      "ru": "В какой четверти точка (4,−2)?",
      "kk": "(4,−2) нүктесі қай ширекте?",
      "en": "Which quadrant contains (4,−2)?"
    }
  ],
  [
    "R13-FM-034",
    {
      "kk": "(−2, 3) және (5, 3) нүктелерінің арақашықтығы",
      "ru": "Расстояние между (−2, 3) и (5, 3)",
      "en": "Distance between (−2, 3) and (5, 3)"
    },
    {
      "ru": "Найди расстояние между (−4,1) и (3,1).",
      "kk": "(−4,1) және (3,1) арақашықтығын тап.",
      "en": "Find the distance between (−4,1) and (3,1)."
    }
  ],
  [
    "R13-FM-035",
    {
      "kk": "4, 9, 14, 19, … арифметикалық прогрессиясының келесі мүшесін табыңыз.",
      "ru": "4, 9, 14, 19, … найдите следующий член при постоянной разности",
      "en": "Find the next term of the arithmetic sequence 4, 9, 14, 19, …"
    },
    {
      "ru": "Найди следующий член арифметической прогрессии 18,14,10,6,…",
      "kk": "18,14,10,6,… арифметикалық прогрессиясының келесі мүшесін тап.",
      "en": "Find the next arithmetic term: 18,14,10,6,…"
    }
  ],
  [
    "R13-FM-036",
    {
      "ru": "Найдите y при x=0, 1, 2 для y=2x+3. Запишите три значения по порядку через запятую.",
      "kk": "y=2x+3 үшін x=0, 1, 2 болғандағы y мәндерін табыңыз. Үш мәнді ретімен үтір арқылы жазыңыз.",
      "en": "Find y for x=0, 1, 2 given y=2x+3. Enter three values in order, separated by commas."
    },
    {
      "ru": "Для y=3x−1 найди y при x=0,1,2. Ответ через запятую.",
      "kk": "y=3x−1 үшін x=0,1,2 кезінде y тап. Жауапты үтірмен жаз.",
      "en": "For y=3x−1 find y at x=0,1,2. Separate outputs with commas."
    }
  ],
  [
    "R13-FM-037",
    {
      "kk": "4, 7, 7, 10, 12 сандарының арифметикалық ортасы",
      "ru": "Среднее арифметическое 4, 7, 7, 10, 12",
      "en": "Mean of 4, 7, 7, 10, 12"
    },
    {
      "ru": "Найди среднее 2,6,6,10.",
      "kk": "2,6,6,10 сандарының арифметикалық ортасын тап.",
      "en": "Find the mean of 2,6,6,10."
    }
  ],
  [
    "R13-FM-038",
    {
      "kk": "3, 9, 5, 12 сандарының медианасы",
      "ru": "Медиана чисел 3, 9, 5, 12",
      "en": "Median of 3, 9, 5, 12"
    },
    {
      "ru": "Найди медиану 8,1,6,4.",
      "kk": "8,1,6,4 медианасын тап.",
      "en": "Find the median of 8,1,6,4."
    }
  ],
  [
    "R13-FM-039",
    {
      "kk": "Қапта 3 көк, 7 қызыл шар бар. Әр шардың алыну ықтималдығы бірдей. Көк шардың алыну ықтималдығы қандай?",
      "ru": "В мешке 3 синих и 7 красных шаров. Каждый шар выбирается с одинаковой вероятностью. Какова вероятность достать синий?",
      "en": "A bag contains 3 blue and 7 red balls. Probability of drawing a blue ball uniformly at random?"
    },
    {
      "ru": "В мешке 4 зелёных и 6 жёлтых шаров. Вероятность зелёного?",
      "kk": "Қапта 4 жасыл, 6 сары шар бар. Жасыл шар ықтималдығы?",
      "en": "A bag has 4 green and 6 yellow balls. Probability of green?"
    }
  ],
  [
    "R13-FM-040",
    {
      "kk": "√81 + 2³",
      "ru": "√81 + 2³",
      "en": "√81 + 2³"
    },
    {
      "ru": "Вычисли √64+3².",
      "kk": "√64+3² мәнін есепте.",
      "en": "Evaluate √64+3²."
    }
  ]
]
def reference_equal(actual, expected):
    actual = str(actual).replace("−", "-").strip()
    expected = str(expected).replace("−", "-").strip()
    try:
        return F(actual) == F(expected)
    except (ValueError, ZeroDivisionError):
        return actual == expected

def verify_foundation(qs):
    primary = [
        F(3,4)+F(1,8), F(5,6)-F(1,4), F(2,3)*F(9,10), F(3,5)/F(9,10),
        F(5,8)*24, F("4.8")+F("0.75"), F("2.4")*F("0.35"), F("7.2")/F("0.6"),
        -7+12-9, -4*(3-8), 18-2*(3+4), gcd(18,24), lcm(6,14),
        f"{28//gcd(28,42)}:{42//gcd(28,42)}", 45*F(2,5), F(900,3)*7,
        F(30)/F("2.5"), F(15,100)*240, 8000*F(75,100),
        f"{F(650-500,500)*100}%", F(4800)/F("0.8"), 31-13, F(28+7,5),
        F(27,3)-4, F(20-2,7-4), f"{4-2}a+{3+5}", 3*(-2)**2-(-2),
        f"{34//2-11} cm", f"{12*7//2} cm²", f"{180-48-67}°",
        f"{4**3} cm³", f"{8*6-2*3} cm²", "II", abs(5-(-2)), 19+(19-14),
        ",".join(str(2*x+3) for x in range(3)), mean([4,7,7,10,12]),
        median([3,9,5,12]), F(3,3+7), isqrt(81)+2**3,
    ]
    transfer = [
        F(2,3)+F(1,6), F(7,8)-F(1,6), F(3,4)*F(8,9), F(4,7)/F(2,3),
        F(3,7)*42, F("6.7")+F("0.48"), F("1.6")*F("0.25"), F("8.4")/F("0.7"),
        -8+13-10, -3*(2-9), 25-3*(2+5), gcd(28,42), lcm(8,12),
        f"{36//gcd(36,54)}:{54//gcd(36,54)}", 56*F(3,7), F(600,4)*9,
        F(42)/F("3.5"), F(35,100)*160, 12000*F(70,100),
        f"{F(1000-800,800)*100}%", F(7000)/F("0.7"), 42-17, F(38+4,6),
        F(36,4)-2, F(16-1,8-5), f"{9-4}b+{2+6}", 2*(-3)**2-(-3),
        50//2-16, 9*8//2, f"{180-35-85}°", 5**3, 10*7-3*4, "IV",
        abs(3-(-4)), 6+(6-10), ",".join(str(3*x-1) for x in range(3)),
        mean([2,6,6,10]), median([8,1,6,4]), F(4,4+6), isqrt(64)+3**2,
    ]
    require(len(qs) == len(primary) == len(transfer) == len(FOUNDATION_STEMS) == 40, "Foundation reference count")
    for q, expected, extra_expected, snapshot in zip(qs, primary, transfer, FOUNDATION_STEMS):
        t = q["pedagogy"]["transfer"]
        require([q["id"], q["stem"], t["prompt"]] == snapshot, f"{q['id']}: reviewed stem changed; requalification required")
        require(reference_equal(q["answer"], expected), f"{q['id']}: main mathematical answer")
        require(reference_equal(t["answer"], extra_expected), f"{q['id']}: transfer mathematical answer")
    require(not reference_equal("7/9", F(7,8)), "negative reference control")
    require(reference_equal("0.875", F(7,8)), "equivalent fraction control")
    require(not reference_equal("6 cm²", "6 cm"), "unit negative control")
    print("Foundation reference calculations: 40 main + 40 transfer answers PASS (author-side; not independent pedagogy)")

def normalized_text(value):
    return " ".join(unicodedata.normalize("NFKC", str(value or "")).lower().replace("−", "-").replace("–", "-").split())

def duplicate_fingerprint(q):
    # Include full task context and sorted choices, not just the generic prompt.
    return (normalized_text(q.get("stem_en") or q.get("stem", {}).get("en")),
            normalized_text(q.get("passage_en")), normalized_text(q.get("prompt_en")),
            json.dumps(q.get("given"), ensure_ascii=False, sort_keys=True),
            tuple(sorted(normalized_text(o) for o in (q.get("options_en") or []))))

KNOWN_EXACT_DUPLICATES = {
    frozenset(("PV2-MIX-ALG-16", "PV2-DR-ALG-linear_inequalities-1-06")),
    frozenset(("PV2-DR-ADV-absolute_value-1-10", "PV2-DR-ADV-absolute_value-2-02")),
}
def audit_duplicates(items):
    groups = {}
    for q in items:
        groups.setdefault(duplicate_fingerprint(q), []).append(q)
    duplicates = [g for g in groups.values() if len(g)>1]
    observed = {frozenset(q["id"] for q in g) for g in duplicates}
    for g in duplicates:
        answers = {normalized_text(q.get("answer", q.get("answer_en"))) for q in g}
        require(len(answers) == 1, f"duplicate with conflicting answers: {[q['id'] for q in g]}")
        print("REGISTERED EXACT DUPLICATE:", ", ".join(q["id"] for q in g))
    require(observed <= KNOWN_EXACT_DUPLICATES, "new exact duplicate group: review and register explicitly")
    print(f"Exact duplicate groups: {len(duplicates)}; redundant records: {sum(len(g)-1 for g in duplicates)}. IDs retained for progress compatibility. Near-duplicate review pending.")

REFERENCE_DP = [
    ("PV2-DR-PSD-one_variable_statistics-1-03", {"en":"Find mean of 3,5,7,9.","ru":"Найдите среднее чисел 3,5,7,9.","kk":"3,5,7,9 сандарының арифметикалық ортасын табыңыз."}, F(3+5+7+9,4)),
    ("PV2-DR-PSD-one_variable_statistics-1-04", {"en":"Find median of 2,4,8,10,20.","ru":"Найдите медиану 2,4,8,10,20.","kk":"2,4,8,10,20 сандарының медианасын табыңыз."}, median([2,4,8,10,20])),
    ("PV2-DR-PSD-one_variable_statistics-1-05", {"en":"Find range of 4,5,5,6,30.","ru":"Найдите размах 4,5,5,6,30.","kk":"4,5,5,6,30 сандарының өзгеріс ауқымын табыңыз."}, 30-4),
    ("PV2-DR-PSD-one_variable_statistics-1-06", {"en":"Mean of five numbers is 12. Find their sum.","ru":"Среднее пяти чисел равно 12. Найдите их сумму.","kk":"Бес санның арифметикалық ортасы 12. Қосындысын табыңыз."}, 5*12),
    ("PV2-DR-PSD-one_variable_statistics-2-01", {"en":"Add 10 to every value. By how much does mean change?","ru":"К каждому значению прибавили 10. На сколько изменится среднее?","kk":"Әр мәнге 10 қосылды. Орташа мән қаншаға өзгереді?"}, 10),
    ("PV2-DR-PSD-one_variable_statistics-2-02", {"en":"Add 10 to every value. By how much does standard deviation change?","ru":"К каждому значению прибавили 10. На сколько изменится стандартное отклонение?","kk":"Әр мәнге 10 қосылды. Стандартты ауытқу қаншаға өзгереді?"}, 0),
    ("PV2-DR-PSD-one_variable_statistics-2-03", {"en":"Multiply every value by 2. By what factor does standard deviation change?","ru":"Каждое значение умножили на 2. Во сколько раз изменится стандартное отклонение?","kk":"Әр мән 2-ге көбейтілді. Стандартты ауытқу неше есе өзгереді?"}, 2),
    ("PV2-DR-PSD-one_variable_statistics-2-05", {"en":"If Q1=12 and Q3=20, find IQR.","ru":"Если Q1=12 и Q3=20, найдите межквартильный размах IQR.","kk":"Q1=12 және Q3=20 болса, квартильаралық ауқым IQR табыңыз."}, 20-12),
    ("PV2-DR-PSD-one_variable_statistics-2-08", {"en":"20 students average 70; 30 students average 80. Find combined mean.","ru":"Средний балл 20 учеников равен 70, 30 учеников — 80. Найдите общее среднее.","kk":"20 оқушының орташа балы 70, 30 оқушыныкі 80. Жалпы орташа балды табыңыз."}, F(20*70+30*80,20+30)),
    ("PV2-DR-PSD-one_variable_statistics-2-09", {"en":"Five numbers have mean 12. Four are 10,11,13,14. Find fifth.","ru":"Среднее пяти чисел равно 12. Четыре числа: 10,11,13,14. Найдите пятое.","kk":"Бес санның ортасы 12. Төртеуі 10,11,13,14. Бесіншісін табыңыз."}, 5*12-(10+11+13+14)),
    ("PV2-DR-PSD-one_variable_statistics-2-10", {"en":"Five values have mean 18. A sixth value is added and new mean is 20. Find added value.","ru":"Среднее пяти значений равно 18. Добавили шестое, новое среднее 20. Найдите добавленное значение.","kk":"Бес мәннің ортасы 18. Алтыншы мән қосылғанда жаңа орта 20. Қосылған мәнді табыңыз."}, 6*20-5*18),
    ("PV2-DR-PSD-percentages-1-03", {"en":"Find 30% of 90.","ru":"Найдите 30% от 90.","kk":"90 санының 30%-ын табыңыз."}, 90*F(30,100)),
    ("PV2-DR-PSD-percentages-1-04", {"en":"A $50 item is discounted 10%. Find sale price.","ru":"Товар за $50 продаётся со скидкой 10%. Найдите новую цену.","kk":"$50 тұратын тауар 10% жеңілдікпен сатылады. Жаңа бағасын табыңыз."}, 50*F(90,100)),
    ("PV2-DR-PSD-percentages-1-05", {"en":"A value rises from 400 to 460. Find percent increase.","ru":"Величина выросла с 400 до 460. Найдите процент роста.","kk":"Шама 400-ден 460-қа өсті. Өсу пайызын табыңыз."}, F(460-400,400)*100),
    ("PV2-DR-PSD-percentages-1-06", {"en":"After a 20% discount, a product costs $96. Find original price.","ru":"После скидки 20% товар стоит $96. Найдите исходную цену.","kk":"20% жеңілдіктен кейін тауар $96 тұрады. Бастапқы бағасын табыңыз."}, F(96)/F(80,100)),
    ("PV2-DR-PSD-percentages-1-07", {"en":"A quantity of 250 increases by 8%. Find new value.","ru":"Величина 250 увеличивается на 8%. Найдите новое значение.","kk":"250 шамасы 8%-ға өседі. Жаңа мәнін табыңыз."}, 250*F(108,100)),
    ("PV2-DR-PSD-percentages-1-08", {"en":"A bill is $80 before 7.5% tax. Find the tax amount.","ru":"Счёт $80 до налога 7,5%. Найдите сумму налога.","kk":"7,5% салыққа дейін шот $80. Салық сомасын табыңыз."}, 80*F(75,1000)),
    ("PV2-DR-PSD-percentages-1-10", {"en":"A value increases 10% twice. Find total percent increase.","ru":"Величина дважды увеличивается на 10%. Найдите общий процент роста.","kk":"Шама екі рет 10%-ға өседі. Жалпы өсу пайызын табыңыз."}, (F(110,100)**2-1)*100),
    ("PV2-DR-PSD-percentages-2-01", {"en":"After a 25% increase, a value is 125. Find original.","ru":"После увеличения на 25% величина равна 125. Найдите исходное значение.","kk":"25% өсімнен кейін шама 125. Бастапқы мәнін табыңыз."}, F(125)/F(125,100)),
    ("PV2-DR-PSD-percentages-2-02", {"en":"Start 100, increase 20%, then decrease 20%. Find final value.","ru":"Начните со 100, увеличьте на 20%, затем уменьшите на 20%. Найдите итог.","kk":"100-ден бастаңыз, 20%-ға арттырып, кейін 20%-ға азайтыңыз. Соңғы мәнді табыңыз."}, 100*F(120,100)*F(80,100)),
    ("PV2-DR-PSD-percentages-2-03", {"en":"Population rises 800→920. Find percent increase.","ru":"Население выросло с 800 до 920. Найдите процент роста.","kk":"Халық саны 800-ден 920-ға өсті. Өсу пайызын табыңыз."}, F(920-800,800)*100),
    ("PV2-DR-PSD-percentages-2-04", {"en":"$80 increased 25%, then discounted 20%. Find final price.","ru":"Цену $80 увеличили на 25%, затем снизили на 20%. Найдите итоговую цену.","kk":"$80 бағаны 25%-ға арттырып, кейін 20%-ға төмендетті. Соңғы бағасын табыңыз."}, 80*F(125,100)*F(80,100)),
    ("PV2-DR-PSD-percentages-2-05", {"en":"A rate rises from 40% to 50%. Find the relative percent increase, not percentage-point increase.","ru":"Показатель вырос с 40% до 50%. Найдите относительный процент роста, не процентные пункты.","kk":"Көрсеткіш 40%-дан 50%-ға өсті. Пайыздық тармақты емес, салыстырмалы өсу пайызын табыңыз."}, F(50-40,40)*100),
    ("PV2-DR-PSD-percentages-2-06", {"en":"Price is discounted 30%, then 10% tax is added. Compared with original, what percent lower is final price?","ru":"После скидки 30% начислили налог 10%. На сколько процентов итог ниже исходной цены?","kk":"30% жеңілдіктен кейін 10% салық қосылды. Соңғы баға бастапқыдан неше пайызға төмен?"}, (1-F(70,100)*F(110,100))*100),
    ("PV2-DR-PSD-percentages-2-07", {"en":"A quantity grows 5% for 3 periods. Find total percent increase, to 4 decimal places.","ru":"Величина растёт на 5% три периода. Найдите общий процент роста с четырьмя десятичными знаками.","kk":"Шама үш кезеңде 5%-дан өседі. Жалпы өсімді үтірден кейін төрт таңбамен табыңыз."}, (F(105,100)**3-1)*100),
    ("PV2-DR-PSD-percentages-2-08", {"en":"After a 15% decrease, value is 170. Find original.","ru":"После уменьшения на 15% величина равна 170. Найдите исходное значение.","kk":"15%-ға азайғаннан кейін шама 170. Бастапқы мәнді табыңыз."}, F(170)/F(85,100)),
    ("PV2-DR-PSD-percentages-2-09", {"en":"A is 25% greater than B. If A=100, find B.","ru":"A на 25% больше B. Если A=100, найдите B.","kk":"A шамасы B-дан 25%-ға үлкен. A=100 болса, B табыңыз."}, F(100)/F(125,100)),
    ("PV2-DR-PSD-percentages-2-10", {"en":"A price is increased by p%, then discounted 20%, returning exactly to original. Find p.","ru":"Цену увеличили на p%, затем снизили на 20%, вернувшись точно к исходной. Найдите p.","kk":"Бағаны p%-ға арттырып, кейін 20%-ға азайтқанда бастапқы баға шықты. p табыңыз."}, (1/F(80,100)-1)*100),
    ("PV2-DR-PSD-probability_conditional_probability-1-03", {"en":"Fair die: probability of rolling 5. Enter fraction numerator when denominator is 6.","ru":"Честный шестигранный кубик. Найдите вероятность выпадения 5. Введите числитель дроби со знаменателем 6.","kk":"Әділ алты қырлы текше. 5 түсу ықтималдығын табыңыз. Бөлімі 6 болатын бөлшектің алымын енгізіңіз."}, 1),
    ("PV2-DR-PSD-probability_conditional_probability-1-04", {"en":"Bag has 3 red, 7 blue. Find probability red as decimal.","ru":"В мешке 3 красных и 7 синих шаров. Найдите вероятность случайно выбрать красный в виде десятичной дроби.","kk":"Қапта 3 қызыл және 7 көк шар бар. Кездейсоқ қызыл шар алу ықтималдығын ондық бөлшекпен жазыңыз."}, F(3,3+7)),
    ("PV2-DR-PSD-probability_conditional_probability-1-05", {"en":"If P(A)=0.35, find P(not A).","ru":"Если P(A)=0,35, найдите P(не A).","kk":"P(A)=0,35 болса, P(A емес) табыңыз."}, 1-F(35,100)),
    ("PV2-DR-PSD-probability_conditional_probability-1-06", {"en":"20 juniors; 8 take physics. Given junior, find probability of physics as decimal.","ru":"Из 20 учеников младшей группы 8 изучают физику. Найдите вероятность изучения физики при выборе ученика этой группы. Ответ десятичной дробью.","kk":"Кіші топтағы 20 оқушының 8-і физика оқиды. Осы топтан кездейсоқ таңдалған оқушының физика оқу ықтималдығын ондық бөлшекпен табыңыз."}, F(8,20)),
    ("PV2-DR-PSD-probability_conditional_probability-1-08", {"en":"Independent events have P(A)=.4, P(B)=.5. Find P(A and B).","ru":"Независимые события имеют P(A)=0,4 и P(B)=0,5. Найдите P(A и B).","kk":"Тәуелсіз оқиғалар үшін P(A)=0,4 және P(B)=0,5. P(A және B) табыңыз."}, F(4,10)*F(5,10)),
    ("PV2-DR-PSD-probability_conditional_probability-1-10", {"en":"Of 24 Spanish students, 15 play on a team. Given Spanish, find probability team as a fraction in simplest form; enter numerator.","ru":"Из 24 изучающих испанский 15 играют в команде. Найдите условную вероятность участия в команде, сократите дробь и введите числитель.","kk":"Испан тілін оқитын 24 оқушының 15-і командада ойнайды. Командада ойнаудың шартты ықтималдығын табыңыз, бөлшекті қысқартып, алымын енгізіңіз."}, 15//gcd(15,24)),
    ("PV2-DR-PSD-probability_conditional_probability-2-01", {"en":"40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Find P(team) as decimal.","ru":"Всего 40 учеников. 24 изучают испанский, из них 15 играют в команде. Из остальных 16 учеников 5 играют в команде. Найдите P(участие в команде) десятичной дробью.","kk":"Барлығы 40 оқушы. 24-і испан тілін оқиды, олардың 15-і командада ойнайды. Қалған 16 оқушының 5-еуі командада ойнайды. P(командада ойнау) мәнін ондық бөлшекпен табыңыз."}, F(15+5,40)),
    ("PV2-DR-PSD-probability_conditional_probability-2-02", {"en":"40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Find P(team | Spanish). Enter denominator of the unsimplified fraction.","ru":"Всего 40 учеников. 24 изучают испанский, из них 15 играют в команде. Из остальных 16 учеников 5 играют в команде. Найдите P(команда | испанский). Введите знаменатель несокращённой дроби.","kk":"Барлығы 40 оқушы. 24-і испан тілін оқиды, олардың 15-і командада ойнайды. Қалған 16 оқушының 5-еуі командада ойнайды. P(команда | испан тілі) табыңыз. Қысқартылмаған бөлшектің бөлімін енгізіңіз."}, 24),
    ("PV2-DR-PSD-probability_conditional_probability-2-03", {"en":"40 students total. 24 study Spanish; 15 of those play on a team. Of the 16 non-Spanish students, 5 play on a team. Find P(Spanish | team) as decimal.","ru":"Всего 40 учеников. 24 изучают испанский, из них 15 играют в команде. Из остальных 16 учеников 5 играют в команде. Найдите P(испанский | команда) десятичной дробью.","kk":"Барлығы 40 оқушы. 24-і испан тілін оқиды, олардың 15-і командада ойнайды. Қалған 16 оқушының 5-еуі командада ойнайды. P(испан тілі | команда) мәнін ондық бөлшекпен табыңыз."}, F(15,15+5)),
    ("PV2-DR-PSD-probability_conditional_probability-2-05", {"en":"Independent events have P(A)=.6, P(B)=.3. Find P(A and B).","ru":"Независимые события имеют P(A)=0,6, P(B)=0,3. Найдите P(A и B).","kk":"Тәуелсіз оқиғалар үшін P(A)=0,6, P(B)=0,3. P(A және B) табыңыз."}, F(6,10)*F(3,10)),
    ("PV2-DR-PSD-probability_conditional_probability-2-06", {"en":"Mutually exclusive events have P(A)=.4, P(B)=.2. Find P(A or B).","ru":"Несовместные события имеют P(A)=0,4 и P(B)=0,2. Найдите P(A или B).","kk":"Үйлесімсіз оқиғалар үшін P(A)=0,4 және P(B)=0,2. P(A немесе B) табыңыз."}, F(4,10)+F(2,10)),
    ("PV2-DR-PSD-probability_conditional_probability-2-07", {"en":"If P(A)=.72, find P(not A).","ru":"Если P(A)=0,72, найдите P(не A).","kk":"P(A)=0,72 болса, P(A емес) табыңыз."}, 1-F(72,100)),
    ("PV2-DR-PSD-probability_conditional_probability-2-08", {"en":"Bag has 3 red,2 blue. Without replacement, find P(red then red) as decimal.","ru":"В мешке 3 красных и 2 синих шара. Без возвращения найдите вероятность двух красных подряд, десятичной дробью.","kk":"Қапта 3 қызыл, 2 көк шар бар. Қайтарусыз қатарынан екі қызыл алу ықтималдығын ондық бөлшекпен табыңыз."}, F(3,5)*F(2,4)),
    ("PV2-DR-PSD-ratios_rates_units-1-03", {"en":"5 notebooks cost $15. Find dollars per notebook.","ru":"5 тетрадей стоят $15. Найдите цену одной тетради в долларах.","kk":"5 дәптер $15 тұрады. Бір дәптердің доллармен бағасын табыңыз."}, F(15,5)),
    ("PV2-DR-PSD-ratios_rates_units-1-04", {"en":"A runner covers 24 km in 3 h. Find km/h.","ru":"Бегун преодолевает 24 км за 3 часа. Найдите скорость в км/ч.","kk":"Жүгіруші 3 сағатта 24 км жүреді. Жылдамдығын км/сағ-пен табыңыз."}, F(24,3)),
    ("PV2-DR-PSD-ratios_rates_units-1-05", {"en":"Flour:sugar=3:2. If flour=12 cups, find sugar cups.","ru":"Мука и сахар в отношении 3:2. Муки 12 чашек. Сколько чашек сахара?","kk":"Ұн мен қант қатынасы 3:2. Ұн 12 кесе. Қант неше кесе?"}, F(12,3)*2),
    ("PV2-DR-PSD-ratios_rates_units-1-06", {"en":"Convert 2.5 hours to minutes.","ru":"Переведите 2,5 часа в минуты.","kk":"2,5 сағатты минутқа айналдырыңыз."}, F(25,10)*60),
    ("PV2-DR-PSD-ratios_rates_units-1-07", {"en":"y is directly proportional to x, and y=18 when x=4. Find k in y=kx.","ru":"y прямо пропорционально x, y=18 при x=4. Найдите k в y=kx.","kk":"y шамасы x-ке тура пропорционал, x=4 кезінде y=18. y=kx теңдеуіндегі k табыңыз."}, F(18,4)),
    ("PV2-DR-PSD-ratios_rates_units-1-10", {"en":"Map scale 1 cm : 8 km. A map distance is 6.5 cm. Find actual km.","ru":"Масштаб карты 1 см : 8 км. На карте 6,5 см. Найдите действительное расстояние в км.","kk":"Карта масштабы 1 см : 8 км. Картада 6,5 см. Нақты қашықтықты км-мен табыңыз."}, F(65,10)*8),
    ("PV2-DR-PSD-ratios_rates_units-2-01", {"en":"A car travels 60 km/h for 2.5 h. Find distance in km.","ru":"Автомобиль едет 60 км/ч в течение 2,5 часа. Найдите расстояние в км.","kk":"Автокөлік 2,5 сағат бойы 60 км/сағ жылдамдықпен жүреді. Қашықтықты км-мен табыңыз."}, 60*F(25,10)),
    ("PV2-DR-PSD-ratios_rates_units-2-02", {"en":"Convert 72 km/h to m/s.","ru":"Переведите 72 км/ч в м/с.","kk":"72 км/сағ шамасын м/с-қа айналдырыңыз."}, F(72*1000,3600)),
    ("PV2-DR-PSD-ratios_rates_units-2-03", {"en":"A similarity scale factor is 3. By what factor does area change?","ru":"Коэффициент подобия равен 3. Во сколько раз изменится площадь?","kk":"Ұқсастық коэффициенті 3. Аудан неше есе өзгереді?"}, 3**2),
    ("PV2-DR-PSD-ratios_rates_units-2-04", {"en":"A recipe uses 300 g for 5 servings. At same rate, grams for 8 servings?","ru":"Для 5 порций нужно 300 г. При той же пропорции сколько граммов для 8 порций?","kk":"5 үлеске 300 г қажет. Сол қатынаста 8 үлеске неше грамм қажет?"}, F(300,5)*8),
    ("PV2-DR-PSD-ratios_rates_units-2-07", {"en":"y=7.5x. Find y when x=12.","ru":"y=7,5x. Найдите y при x=12.","kk":"y=7,5x. x=12 кезінде y табыңыз."}, F(75,10)*12),
    ("PV2-DR-PSD-ratios_rates_units-2-08", {"en":"Convert 2.5 days to hours.","ru":"Переведите 2,5 суток в часы.","kk":"2,5 тәулікті сағатқа айналдырыңыз."}, F(25,10)*24),
    ("PV2-DR-PSD-ratios_rates_units-2-09", {"en":"Density = mass/volume. A sample has mass 540 g and volume 60 cm³. Find density.","ru":"Плотность равна массе, делённой на объём. Масса 540 г, объём 60 см³. Найдите плотность в г/см³.","kk":"Тығыздық масса мен көлемнің қатынасына тең. Масса 540 г, көлем 60 см³. Тығыздықты г/см³-пен табыңыз."}, F(540,60)),
    ("PV2-DR-PSD-ratios_rates_units-2-10", {"en":"A car travels 180 miles on 6 gallons. At same rate, fuel costs $3.80/gallon. Find fuel cost for 300 miles.","ru":"Автомобиль проезжает 180 миль на 6 галлонах. При том же расходе и цене $3,80 за галлон найдите стоимость топлива на 300 миль.","kk":"Автокөлік 6 галлонмен 180 миль жүреді. Сол тиімділікте және галлоны $3,80 болса, 300 мильге жанармай құнын табыңыз."}, F(300)*F(6,180)*F(380,100)),
    ("PV2-DR-PSD-sampling_margin_of_error-1-03", {"en":"Estimate 62% with margin ±3 points. Find lower endpoint.","ru":"Оценка 62%, погрешность ±3 процентных пункта. Найдите нижнюю границу.","kk":"Бағалау 62%, қателік шегі ±3 пайыздық тармақ. Төменгі шекараны табыңыз."}, 62-3),
    ("PV2-DR-PSD-sampling_margin_of_error-1-04", {"en":"Estimate 54% with margin ±4 points. Find upper endpoint.","ru":"Оценка 54%, погрешность ±4 процентных пункта. Найдите верхнюю границу.","kk":"Бағалау 54%, қателік шегі ±4 пайыздық тармақ. Жоғарғы шекараны табыңыз."}, 54+4),
    ("PV2-DR-PSD-sampling_margin_of_error-2-03", {"en":"Estimate 55% ±4 points. Find interval width in percentage points.","ru":"Оценка 55% ±4 процентных пункта. Найдите ширину интервала в процентных пунктах.","kk":"Бағалау 55% ±4 пайыздық тармақ. Аралық енін пайыздық тармақпен табыңыз."}, 2*4),
    ("PV2-DR-PSD-two_variable_data_scatterplots-1-03", {"en":"For model y=3x+10, find predicted y at x=5.","ru":"Для модели y=3x+10 найдите прогноз при x=5.","kk":"y=3x+10 моделі үшін x=5 кезіндегі болжамды табыңыз."}, 3*5+10),
    ("PV2-DR-PSD-two_variable_data_scatterplots-1-05", {"en":"Model predicts 89; observed value is 86. Find residual.","ru":"Модель предсказывает 89, наблюдаемое значение 86. Найдите остаток.","kk":"Модель 89 болжайды, бақыланған мән 86. Қалдықты табыңыз."}, 86-89),
    ("PV2-DR-PSD-two_variable_data_scatterplots-1-10", {"en":"Model y=12-0.8x; at x=5 observed y=10. Find residual.","ru":"Модель y=12−0,8x; при x=5 наблюдается y=10. Найдите остаток.","kk":"y=12−0,8x моделі; x=5 кезінде y=10 бақыланады. Қалдықты табыңыз."}, 10-(12-F(8,10)*5)),
    ("PV2-DR-PSD-two_variable_data_scatterplots-2-02", {"en":"Residual = observed 26 - predicted 30. Find residual.","ru":"Найдите остаток: наблюдаемое 26, прогноз 30.","kk":"Қалдықты табыңыз: бақыланған мән 26, болжам 30."}, 26-30),
]

REFERENCE_DG = [
    ("PV2-DR-GEO-area_volume-1-03", {"en":"Rectangle length 9, width 4. Find area.","ru":"Длина прямоугольника 9, ширина 4. Найдите площадь.","kk":"Тіктөртбұрыштың ұзындығы 9, ені 4. Ауданын табыңыз."}, 9*4),
    ("PV2-DR-GEO-area_volume-1-04", {"en":"Rectangle sides 7 and 5. Find perimeter.","ru":"Стороны прямоугольника 7 и 5. Найдите периметр.","kk":"Тіктөртбұрыш қабырғалары 7 және 5. Периметрін табыңыз."}, 2*(7+5)),
    ("PV2-DR-GEO-area_volume-1-05", {"en":"Circle radius 5 has area kπ. Find k.","ru":"Площадь круга радиусом 5 равна kπ. Найдите k.","kk":"Радиусы 5 дөңгелектің ауданы kπ. k мәнін табыңыз."}, 5**2),
    ("PV2-DR-GEO-area_volume-1-06", {"en":"Rectangular prism 3×4×10. Find volume.","ru":"Размеры прямоугольного параллелепипеда 3×4×10. Найдите объём.","kk":"Тікбұрышты параллелепипедтің өлшемдері 3×4×10. Көлемін табыңыз."}, 3*4*10),
    ("PV2-DR-GEO-area_volume-1-07", {"en":"Cylinder r=3,h=8 has volume kπ. Find k.","ru":"Цилиндр с r=3 и h=8 имеет объём kπ. Найдите k.","kk":"r=3 және h=8 цилиндрінің көлемі kπ. k табыңыз."}, 3**2*8),
    ("PV2-DR-GEO-area_volume-1-09", {"en":"A circle has diameter 10. Find radius.","ru":"Диаметр окружности 10. Найдите радиус.","kk":"Шеңбер диаметрі 10. Радиусын табыңыз."}, F(10,2)),
    ("PV2-DR-GEO-area_volume-1-10", {"en":"All dimensions of a solid double. By what factor does volume change?","ru":"Все линейные размеры тела удвоили. Во сколько раз изменился объём?","kk":"Дененің барлық сызықтық өлшемдері екі еселенді. Көлем неше есе өзгерді?"}, 2**3),
    ("PV2-DR-GEO-area_volume-2-02", {"en":"Triangle base12,height7. Find area.","ru":"Основание треугольника 12, перпендикулярная высота 7. Найдите площадь.","kk":"Үшбұрыш табаны 12, перпендикуляр биіктігі 7. Ауданын табыңыз."}, F(12*7,2)),
    ("PV2-DR-GEO-area_volume-2-03", {"en":"Closed cylinder r=2,h=5 has surface area kπ. Find k.","ru":"Закрытый цилиндр с r=2, h=5 имеет площадь поверхности kπ. Найдите k.","kk":"r=2, h=5 жабық цилиндрінің бет ауданы kπ. k табыңыз."}, 2*2**2+2*2*5),
    ("PV2-DR-GEO-area_volume-2-04", {"en":"A prism has base area18 and height7. Find volume.","ru":"Площадь основания призмы 18, высота 7. Найдите объём.","kk":"Призманың табан ауданы 18, биіктігі 7. Көлемін табыңыз."}, 18*7),
    ("PV2-DR-GEO-area_volume-2-05", {"en":"Linear scale factor is 1.5. Find area scale factor.","ru":"Коэффициент линейного подобия 1,5. Найдите коэффициент изменения площади.","kk":"Сызықтық ұқсастық коэффициенті 1,5. Ауданның өзгеру коэффициентін табыңыз."}, F(15,10)**2),
    ("PV2-DR-GEO-area_volume-2-07", {"en":"Rectangular prism dimensions3,4,5. Find surface area.","ru":"Размеры прямоугольного параллелепипеда 3,4,5. Найдите площадь поверхности.","kk":"Тікбұрышты параллелепипед өлшемдері 3,4,5. Бет ауданын табыңыз."}, 2*(3*4+3*5+4*5)),
    ("PV2-DR-GEO-area_volume-2-08", {"en":"Open-top box dimensions4×3×2. Find surface area excluding top.","ru":"Коробка без крышки имеет основание 4×3 и высоту 2. Найдите площадь поверхности без крышки.","kk":"Қақпақсыз қораптың табаны 4×3, биіктігі 2. Қақпақсыз бет ауданын табыңыз."}, 4*3+2*4*2+2*3*2),
    ("PV2-DR-GEO-area_volume-2-09", {"en":"Similar solids have volume ratio64:1. Find corresponding length scale factor.","ru":"Отношение объёмов подобных тел 64:1. Найдите соответствующий линейный коэффициент.","kk":"Ұқсас денелердің көлемдері 64:1 қатынасында. Сәйкес сызықтық коэффициентті табыңыз."}, 4),
    ("PV2-DR-GEO-area_volume-2-10", {"en":"A cylinder keeps same volume. Radius doubles from r to2r. Original height12. Find new height.","ru":"Объём цилиндра не изменяется. Радиус увеличили с r до 2r, прежняя высота 12. Найдите новую высоту.","kk":"Цилиндр көлемі өзгермейді. Радиус r-ден 2r-ге артты, бастапқы биіктік 12. Жаңа биіктікті табыңыз."}, F(12,2**2)),
    ("PV2-DR-GEO-circles-1-01", {"en":"Circle radius7. Find diameter.","ru":"Радиус окружности 7. Найдите диаметр.","kk":"Шеңбер радиусы 7. Диаметрін табыңыз."}, 2*7),
    ("PV2-DR-GEO-circles-1-02", {"en":"Circle radius5 has circumference kπ. Find k.","ru":"Длина окружности радиуса 5 равна kπ. Найдите k.","kk":"Радиусы 5 шеңбердің ұзындығы kπ. k табыңыз."}, 2*5),
    ("PV2-DR-GEO-circles-1-03", {"en":"Circle radius5 has area kπ. Find k.","ru":"Площадь круга радиуса 5 равна kπ. Найдите k.","kk":"Радиусы 5 дөңгелектің ауданы kπ. k табыңыз."}, 5**2),
    ("PV2-DR-GEO-circles-1-06", {"en":"Radius of (x-3)²+(y+2)²=25?","ru":"Найдите радиус окружности (x−3)²+(y+2)²=25.","kk":"(x−3)²+(y+2)²=25 шеңберінің радиусын табыңыз."}, isqrt(25)),
    ("PV2-DR-GEO-circles-1-07", {"en":"Radius10, central angle72°. Arc length=kπ. Find k.","ru":"Радиус 10, центральный угол 72°. Длина дуги kπ. Найдите k.","kk":"Радиус 10, центрлік бұрыш 72°. Доға ұзындығы kπ. k табыңыз."}, F(72,360)*2*10),
    ("PV2-DR-GEO-circles-1-08", {"en":"Central angle100° and inscribed angle intercept same arc. Find inscribed angle.","ru":"Центральный угол 100° и вписанный угол опираются на одну дугу. Найдите вписанный угол.","kk":"100° центрлік бұрыш пен іштей сызылған бұрыш бір доғаға тіреледі. Іштей сызылған бұрышты табыңыз."}, F(100,2)),
    ("PV2-DR-GEO-circles-1-10", {"en":"On unit circle θ=π/3. Find y-coordinate coefficient in √3/2; enter numerator under the radical.","ru":"На единичной окружности θ=π/3. Ордината равна √3/2. Введите число под корнем.","kk":"Бірлік шеңберде θ=π/3. Ордината √3/2-ге тең. Түбір астындағы санды енгізіңіз."}, 3),
    ("PV2-DR-GEO-circles-2-01", {"en":"Convert 3π/4 radians to degrees.","ru":"Переведите 3π/4 радиан в градусы.","kk":"3π/4 радианды градусқа айналдырыңыз."}, F(3,4)*180),
    ("PV2-DR-GEO-circles-2-02", {"en":"Arc formula s=rθ, r=6, θ=π/3. Arc=kπ; find k.","ru":"Длина дуги s=rθ, r=6, θ=π/3. Если s=kπ, найдите k.","kk":"Доға ұзындығы s=rθ, r=6, θ=π/3. s=kπ болса, k табыңыз."}, F(6,3)),
    ("PV2-DR-GEO-circles-2-03", {"en":"Sector radius6, angle90°. Area=kπ; find k.","ru":"Радиус сектора 6, угол 90°. Площадь kπ. Найдите k.","kk":"Сектор радиусы 6, бұрышы 90°. Ауданы kπ. k табыңыз."}, F(90,360)*6**2),
    ("PV2-DR-GEO-circles-2-04", {"en":"x²+y²-6x+4y-12=0. Find radius.","ru":"Найдите радиус x²+y²−6x+4y−12=0.","kk":"x²+y²−6x+4y−12=0 шеңберінің радиусын табыңыз."}, isqrt(12+3**2+2**2)),
    ("PV2-DR-GEO-circles-2-06", {"en":"Circle radius5. External point is13 from center. Tangent length from point to circle?","ru":"Радиус окружности 5. Внешняя точка удалена от центра на 13. Найдите длину отрезка касательной от точки до касания.","kk":"Шеңбер радиусы 5. Сыртқы нүкте центрден 13 қашықтықта. Нүктеден жанасуға дейінгі жанама кесіндісін табыңыз."}, isqrt(13**2-5**2)),
    ("PV2-DR-GEO-circles-2-10", {"en":"x²+y²+4x-6y-12=0 has center (h,k). Find h+k.","ru":"Центр x²+y²+4x−6y−12=0 равен (h,k). Найдите h+k.","kk":"x²+y²+4x−6y−12=0 шеңберінің центрі (h,k). h+k табыңыз."}, -2+3),
    ("PV2-DR-GEO-lines_angles_triangles-1-01", {"en":"Supplementary angles are65° and x°. Find x.","ru":"Сумма углов 65° и x° равна 180°. Найдите x.","kk":"65° және x° бұрыштарының қосындысы 180°. x табыңыз."}, 180-65),
    ("PV2-DR-GEO-lines_angles_triangles-1-02", {"en":"One vertical angle is112°. Find opposite vertical angle.","ru":"Один из вертикальных углов 112°. Найдите противоположный вертикальный угол.","kk":"Вертикаль бұрыштардың біреуі 112°. Оған қарсы вертикаль бұрышты табыңыз."}, 112),
    ("PV2-DR-GEO-lines_angles_triangles-1-03", {"en":"Triangle angles45°,55°,x°. Find x.","ru":"Углы треугольника 45°,55°,x°. Найдите x.","kk":"Үшбұрыш бұрыштары 45°,55°,x°. x табыңыз."}, 180-45-55),
    ("PV2-DR-GEO-lines_angles_triangles-1-04", {"en":"A triangle exterior angle has remote interior angles40° and65°. Find exterior angle.","ru":"Два внутренних угла треугольника, несмежных с внешним, равны 40° и 65°. Найдите внешний угол.","kk":"Үшбұрыштың сыртқы бұрышымен сыбайлас емес ішкі бұрыштары 40° және 65°. Сыртқы бұрышты табыңыз."}, 40+65),
    ("PV2-DR-GEO-lines_angles_triangles-1-06", {"en":"Similar triangles: corresponding sides3 and9. Smaller other side5. Find larger corresponding side.","ru":"У подобных треугольников соответственные стороны 3 и 9. Другая сторона меньшего 5. Найдите соответствующую сторону большего.","kk":"Ұқсас үшбұрыштардың сәйкес қабырғалары 3 және 9. Кішісінің басқа қабырғасы 5. Үлкенінің сәйкес қабырғасын табыңыз."}, F(9,3)*5),
    ("PV2-DR-GEO-lines_angles_triangles-1-10", {"en":"Triangle angles are 2x,3x,4x. Find largest angle.","ru":"Углы треугольника 2x,3x,4x. Найдите наибольший.","kk":"Үшбұрыш бұрыштары 2x,3x,4x. Ең үлкенін табыңыз."}, F(180,2+3+4)*4),
    ("PV2-DR-GEO-lines_angles_triangles-2-01", {"en":"Alternate interior angle is68° on parallel lines. Find its equal partner.","ru":"Один накрест лежащий внутренний угол при параллельных прямых равен 68°. Найдите другой.","kk":"Параллель түзулердегі ішкі айқыш бұрыштың біреуі 68°. Екіншісін табыңыз."}, 68),
    ("PV2-DR-GEO-lines_angles_triangles-2-02", {"en":"Isosceles triangle vertex angle40°. Find each base angle.","ru":"Угол при вершине равнобедренного треугольника 40°. Найдите каждый угол при основании.","kk":"Теңбүйірлі үшбұрыштың төбе бұрышы 40°. Табандағы әр бұрышты табыңыз."}, F(180-40,2)),
    ("PV2-DR-GEO-lines_angles_triangles-2-03", {"en":"Exterior angle130°, one remote interior50°. Find other remote interior angle.","ru":"Внешний угол 130°, один несмежный внутренний 50°. Найдите другой.","kk":"Сыртқы бұрыш 130°, сыбайлас емес ішкі бұрыштың бірі 50°. Екіншісін табыңыз."}, 130-50),
    ("PV2-DR-GEO-lines_angles_triangles-2-04", {"en":"Similar triangles have side scale factor2.5. Smaller perimeter24. Find larger perimeter.","ru":"Коэффициент подобия треугольников 2,5. Периметр меньшего 24. Найдите периметр большего.","kk":"Үшбұрыштардың ұқсастық коэффициенті 2,5. Кішісінің периметрі 24. Үлкенінің периметрін табыңыз."}, 24*F(25,10)),
    ("PV2-DR-GEO-lines_angles_triangles-2-07", {"en":"Same-side interior angles on parallel lines: one is117°. Find the other.","ru":"Односторонние внутренние углы при параллельных прямых: один 117°. Найдите второй.","kk":"Параллель түзулердегі ішкі тұстас бұрыштардың біреуі 117°. Екіншісін табыңыз."}, 180-117),
    ("PV2-DR-GEO-lines_angles_triangles-2-08", {"en":"Similar triangles have small sides 4,6,8 and the larger side corresponding to 4 equals 14. Find the larger side corresponding to 6.","ru":"У меньшего из подобных треугольников стороны 4,6,8. Сторона большего, соответствующая 4, равна 14. Найдите сторону, соответствующую 6.","kk":"Ұқсас үшбұрыштардың кішісінің қабырғалары 4,6,8. 4-ке сәйкес үлкен қабырға 14. 6-ға сәйкес қабырғаны табыңыз."}, F(14,4)*6),
    ("PV2-DR-GEO-lines_angles_triangles-2-10", {"en":"Similar triangles have area ratio25:1. A corresponding small side is7. Find large corresponding side.","ru":"Отношение площадей подобных треугольников 25:1. Соответствующая меньшая сторона 7. Найдите большую.","kk":"Ұқсас үшбұрыштар аудандарының қатынасы 25:1. Сәйкес кіші қабырға 7. Үлкенін табыңыз."}, isqrt(25)*7),
    ("PV2-DR-GEO-right_triangles_trigonometry-1-02", {"en":"Right triangle legs3 and4. Find hypotenuse.","ru":"Катеты прямоугольного треугольника 3 и 4. Найдите гипотенузу.","kk":"Тікбұрышты үшбұрыш катеттері 3 және 4. Гипотенузасын табыңыз."}, isqrt(3**2+4**2)),
    ("PV2-DR-GEO-right_triangles_trigonometry-1-04", {"en":"45-45-90 triangle legs7. Hypotenuse=a√2; find a.","ru":"В треугольнике 45°–45°–90° катеты 7. Гипотенуза a√2. Найдите a.","kk":"45°–45°–90° үшбұрышының катеттері 7. Гипотенуза a√2. a табыңыз."}, 7),
    ("PV2-DR-GEO-right_triangles_trigonometry-1-05", {"en":"30-60-90 shortest side4. Find hypotenuse.","ru":"В треугольнике 30°–60°–90° короткий катет 4. Найдите гипотенузу.","kk":"30°–60°–90° үшбұрышының қысқа катеті 4. Гипотенузасын табыңыз."}, 2*4),
    ("PV2-DR-GEO-right_triangles_trigonometry-1-06", {"en":"Opposite6, adjacent8. Find tanθ as decimal.","ru":"Противолежащий θ катет 6, прилежащий 8. Найдите tan θ десятичной дробью.","kk":"θ-ға қарсы катет 6, іргелес катет 8. tan θ ондық бөлшекпен табыңыз."}, F(6,8)),
    ("PV2-DR-GEO-right_triangles_trigonometry-1-08", {"en":"A 13-ft ladder stands5 ft from wall. Find height reached.","ru":"Лестница длиной 13 футов опирается на вертикальную стену; основание в 5 футах от стены. Найдите высоту в футах.","kk":"Ұзындығы 13 фут баспалдақ тік қабырғаға сүйенеді; табаны қабырғадан 5 фут қашық. Биіктікті футпен табыңыз."}, isqrt(13**2-5**2)),
    ("PV2-DR-GEO-right_triangles_trigonometry-1-10", {"en":"Right triangle legs6,8; θ opposite side6. Find sinθ as decimal.","ru":"Катеты 6 и 8; θ напротив катета 6. Найдите sin θ десятичной дробью.","kk":"Катеттер 6 және 8; θ бұрышы 6 катетіне қарсы. sin θ ондық бөлшекпен табыңыз."}, F(6,isqrt(6**2+8**2))),
    ("PV2-DR-GEO-right_triangles_trigonometry-2-02", {"en":"Hypotenuse10, one leg6. Find other leg.","ru":"Гипотенуза 10, один катет 6. Найдите другой катет.","kk":"Гипотенуза 10, бір катет 6. Екінші катетті табыңыз."}, isqrt(10**2-6**2)),
    ("PV2-DR-GEO-right_triangles_trigonometry-2-04", {"en":"If tanθ=3/4, use a 3-4-5 triangle. Find hypotenuse ratio number.","ru":"Если tan θ=3/4, используйте треугольник 3–4–5. Найдите число в отношении, соответствующее гипотенузе.","kk":"tan θ=3/4 болса, 3–4–5 үшбұрышын қолданыңыз. Гипотенузаға сәйкес қатынас санын табыңыз."}, isqrt(3**2+4**2)),
    ("PV2-DR-GEO-right_triangles_trigonometry-2-05", {"en":"In 30-60-90 triangle shortest side6. Find hypotenuse.","ru":"В треугольнике 30°–60°–90° короткий катет 6. Найдите гипотенузу.","kk":"30°–60°–90° үшбұрышының қысқа катеті 6. Гипотенузасын табыңыз."}, 2*6),
    ("PV2-DR-GEO-right_triangles_trigonometry-2-08", {"en":"Angle of elevation θ has tanθ=.75; horizontal distance20. Find height.","ru":"Угол возвышения θ имеет tan θ=0,75; горизонтальное расстояние 20. Найдите превышение по высоте.","kk":"Көтерілу бұрышы θ үшін tan θ=0,75; көлденең қашықтық 20. Биіктік айырмасын табыңыз."}, F(75,100)*20),
    ("PV2-DR-GEO-right_triangles_trigonometry-2-10", {"en":"In a right triangle sinθ=5/13. Let φ be the other acute angle. Write sinφ as a fraction; enter numerator.","ru":"В прямоугольном треугольнике sin θ=5/13. φ — другой острый угол. Запишите sin φ дробью и введите числитель сокращённой дроби.","kk":"Тікбұрышты үшбұрышта sin θ=5/13. φ — екінші сүйір бұрыш. sin φ мәнін бөлшекпен жазып, қысқартылған бөлшек алымын енгізіңіз."}, isqrt(13**2-5**2)),
]
def verify_numeric_drills(qs, references, label):
    numeric = {q["id"]: q for q in qs if not q.get("options_en")}
    require(set(numeric) == {qid for qid, _, _ in references}, f"{label}: numeric reference coverage")
    for qid, stem, expected in references:
        q = numeric[qid]
        require(q["stem"] == stem and q["stem_en"] == stem["en"], f"{qid}: reviewed input changed")
        require(reference_equal(q["answer"], expected), f"{qid}: numeric reference mismatch")
    print(f"{label}: {len(references)} constructed responses PASS (author reference checks)")


REFERENCE_MM = [
    ("PV2-MIX-ALG-02", {"en":"Solve:\n\n5x-9=2x+12","ru":"Решите 5x−9=2x+12.","kk":"5x−9=2x+12 теңдеуін шешіңіз."}, F(12+9,5-2)),
    ("PV2-MIX-ALG-05", {"en":"A line passes through (2,3) and (6,11). What is its slope?","ru":"Прямая проходит через (2,3) и (6,11). Найдите угловой коэффициент.","kk":"Түзу (2,3) және (6,11) арқылы өтеді. Бұрыштық коэффициентін табыңыз."}, F(11-3,6-2)),
    ("PV2-MIX-ALG-08", {"en":"For the line\n\n2x+3y=12\nwhat is the x-intercept?","ru":"Найдите абсциссу пересечения 2x+3y=12 с осью x.","kk":"2x+3y=12 түзуінің x осімен қиылысу абсциссасын табыңыз."}, F(12,2)),
    ("PV2-MIX-ALG-11", {"en":"Solve for x:\n\n\\begin{cases}\nx+y=9\\\\\nx-y=1\n\\end{cases}","ru":"Найдите x в системе: x+y=9; x−y=1.","kk":"x+y=9; x−y=1 жүйесіндегі x-ті табыңыз."}, F(9+1,2)),
    ("PV2-MIX-ALG-12", {"en":"For the system\n\n\\begin{cases}\n2x+3y=13\\\\\nx+y=5\n\\end{cases}\nwhat is the value of y?","ru":"Найдите y в системе: 2x+3y=13; x+y=5.","kk":"2x+3y=13; x+y=5 жүйесіндегі y-ті табыңыз."}, 13-2*5),
    ("PV2-MIX-ALG-15", {"en":"A student has $119. A calculator costs $35, and each notebook costs $12. What is the greatest number of notebooks the student can buy if the total cost cannot exceed $119?","ru":"У ученика $119. Калькулятор стоит $35, тетрадь $12. Сколько тетрадей максимум можно купить?","kk":"Оқушыда $119 бар. Калькулятор $35, дәптер $12 тұрады. Ең көп неше дәптер алуға болады?"}, (119-35)//12),
    ("PV2-MIX-ALG-17", {"en":"If\n\nf(x)=4x-7,\nwhat is f(6)?","ru":"Если f(x)=4x−7, найдите f(6).","kk":"f(x)=4x−7 болса, f(6) табыңыз."}, 4*6-7),
    ("PV2-MIX-ALG-19", {"en":"For what value of k does\n\n(k-1)x+4=3x+4\nhave infinitely many solutions?","ru":"При каком k у (k−1)x+4=3x+4 бесконечно много решений?","kk":"Қандай k кезінде (k−1)x+4=3x+4 теңдеуінің шешімдері шексіз көп?"}, 3+1),
    ("PV2-MIX-ALG-20", {"en":"A subscription charges a one-time fee of $18 plus $5 per month. The total cost was $63. How many months was the subscription active?","ru":"Подписка стоит $18 единовременно и $5 в месяц. Всего заплатили $63. Сколько месяцев действовала подписка?","kk":"Жазылымға бір рет $18 және айына $5 төленеді. Барлығы $63. Жазылым неше ай қолданылды?"}, F(63-18,5)),
    ("PV2-MIX-ADV-01", {"en":"What is the larger solution of\nx^2-5x+6=0?","ru":"Найдите больший корень x²−5x+6=0.","kk":"x²−5x+6=0 теңдеуінің үлкен түбірін табыңыз."}, F(5+isqrt(25-24),2)),
    ("PV2-MIX-ADV-03", {"en":"For what value of k does\nx^2+4x+k=0\nhave exactly one real solution?","ru":"При каком k у x²+4x+k=0 ровно один действительный корень?","kk":"Қандай k кезінде x²+4x+k=0 теңдеуінің дәл бір нақты түбірі бар?"}, F(4**2,4)),
    ("PV2-MIX-ADV-06", {"en":"If (x-2) is a factor of\nP(x)=x^2+kx-6,\nwhat is k?","ru":"Если (x−2) — множитель P(x)=x²+kx−6, найдите k.","kk":"(x−2) P(x)=x²+kx−6 көпмүшесінің көбейткіші болса, k табыңыз."}, F(6-4,2)),
    ("PV2-MIX-ADV-07", {"en":"What is the remainder when\nP(x)=x^3-4x+5\nis divided by (x-2)?","ru":"Найдите остаток от деления P(x)=x³−4x+5 на (x−2).","kk":"P(x)=x³−4x+5 көпмүшесін (x−2)-ге бөлгендегі қалдықты табыңыз."}, 2**3-4*2+5),
    ("PV2-MIX-ADV-10", {"en":"Solve:\n2^{x+1}=16","ru":"Решите 2^(x+1)=16.","kk":"2^(x+1)=16 теңдеуін шешіңіз."}, 4-1),
    ("PV2-MIX-ADV-11", {"en":"Solve:\n\\frac{3}{x-1}=6","ru":"Решите 3/(x−1)=6.","kk":"3/(x−1)=6 теңдеуін шешіңіз."}, 1+F(3,6)),
    ("PV2-MIX-ADV-13", {"en":"Solve:\n\\sqrt{x+5}=4","ru":"Решите √(x+5)=4.","kk":"√(x+5)=4 теңдеуін шешіңіз."}, 4**2-5),
    ("PV2-MIX-ADV-14", {"en":"Solve:\n\\sqrt{x}=x-2","ru":"Решите √x=x−2.","kk":"√x=x−2 теңдеуін шешіңіз."}, 4),
    ("PV2-MIX-ADV-15", {"en":"The equation\n|2x-3|=7\nhas two solutions. What is the sum of the solutions?","ru":"У |2x−3|=7 два решения. Найдите их сумму.","kk":"|2x−3|=7 теңдеуінің екі шешімі бар. Қосындысын табыңыз."}, F(3+7,2)+F(3-7,2)),
    ("PV2-MIX-ADV-17", {"en":"One intersection of\ny=x^2\nand\ny=2x+3\nhas positive x-coordinate. What is that x-coordinate?","ru":"Найдите положительную абсциссу пересечения y=x² и y=2x+3.","kk":"y=x² және y=2x+3 графиктерінің қиылысуының оң абсциссасын табыңыз."}, F(2+isqrt(4+12),2)),
    ("PV2-MIX-ADV-19", {"en":"The quadratic\nx^2-6x+k=0\nhas roots that differ by 4. What is k?","ru":"Корни x²−6x+k=0 различаются на 4. Найдите k.","kk":"x²−6x+k=0 түбірлерінің айырмасы 4. k табыңыз."}, F(6-4,2)*F(6+4,2)),
    ("PV2-MIX-ADV-20", {"en":"For x\\ne2, solve\n\\frac{x^2-4}{x-2}=7.","ru":"При x≠2 решите (x²−4)/(x−2)=7.","kk":"x≠2 кезінде (x²−4)/(x−2)=7 теңдеуін шешіңіз."}, 7-2),
    ("PV2-MIX-PSD-01", {"en":"The ratio of boys to girls in a club is 3:5. There are 40 students total. How many are boys?","ru":"В кружке отношение мальчиков к девочкам 3:5, всего 40 учеников. Сколько мальчиков?","kk":"Үйірмеде ұлдар мен қыздар қатынасы 3:5, барлығы 40 оқушы. Ұлдар нешеу?"}, F(40*3,3+5)),
    ("PV2-MIX-PSD-02", {"en":"A car travels 180 miles in 3 hours at a constant speed. What is the speed in miles per hour?","ru":"Автомобиль проезжает 180 миль за 3 часа с постоянной скоростью. Найдите скорость в милях в час.","kk":"Автокөлік тұрақты жылдамдықпен 3 сағатта 180 миль жүреді. Жылдамдығын миль/сағ-пен табыңыз."}, F(180,3)),
    ("PV2-MIX-PSD-03", {"en":"How many minutes are in 2.5 hours?","ru":"Сколько минут в 2,5 часа?","kk":"2,5 сағатта неше минут бар?"}, F(25,10)*60),
    ("PV2-MIX-PSD-04", {"en":"An item costs $80. Its price increases by 15%. What is the new price, in dollars?","ru":"Товар стоит $80. Цена увеличивается на 15%. Найдите новую цену в долларах.","kk":"Тауар $80 тұрады. Бағасы 15%-ға өседі. Жаңа бағасын доллармен табыңыз."}, 80*F(115,100)),
    ("PV2-MIX-PSD-05", {"en":"After a 20% increase, a price is $120. What was the original price?","ru":"После повышения цены на 20% она составила $120. Какова исходная цена?","kk":"Баға 20%-ға өскеннен кейін $120 болды. Бастапқы баға қандай?"}, F(120)/F(120,100)),
    ("PV2-MIX-PSD-06", {"en":"A quantity increases from 50 to 65. What is the percent increase?","ru":"Величина выросла с 50 до 65. На сколько процентов она увеличилась?","kk":"Шама 50-ден 65-ке өсті. Неше пайызға артты?"}, f"{F(65-50,50)*100}%"),
    ("PV2-MIX-PSD-07", {"en":"What is the mean of 4, 7, 9, 10?","ru":"Найдите среднее арифметическое 4,7,9,10.","kk":"4,7,9,10 сандарының арифметикалық ортасын табыңыз."}, mean([4,7,9,10])),
    ("PV2-MIX-PSD-08", {"en":"Five numbers have a mean of 12. Four of the numbers have a sum of 50. What is the fifth number?","ru":"Среднее пяти чисел 12. Сумма четырёх из них 50. Найдите пятое.","kk":"Бес санның ортасы 12. Төртеуінің қосындысы 50. Бесіншісін табыңыз."}, 5*12-50),
    ("PV2-MIX-PSD-10", {"en":"For the data set\n2, 4, 6, 8, 10, 12, 14, 16\nwhat is the interquartile range (IQR)? Use the median of each half to calculate Q1 and Q3.","ru":"Найдите IQR для 2,4,6,8,10,12,14,16, используя медианы нижней и верхней половин.","kk":"Төменгі және жоғарғы жартының медианаларын қолданып, 2,4,6,8,10,12,14,16 үшін IQR табыңыз."}, F(12+14,2)-F(4+6,2)),
    ("PV2-MIX-PSD-13", {"en":"A line of best fit is\n\ny=2.5x+4.\nWhat value does the model predict when x=8?","ru":"Модель y=2,5x+4. Каков прогноз при x=8?","kk":"y=2,5x+4 моделі. x=8 кезінде болжам қандай?"}, F(25,10)*8+4),
    ("PV2-MIX-PSD-14", {"en":"For x=8, a model predicts 24, but the observed value is 22. What is the residual observed - predicted?","ru":"При x=8 прогноз 24, наблюдаемое значение 22. Найдите остаток: наблюдаемое минус прогноз.","kk":"x=8 кезінде болжам 24, бақыланған мән 22. Қалдықты табыңыз: бақыланған мән минус болжам."}, 22-24),
    ("PV2-MIX-PSD-15", {"en":"A bag contains 3 red balls and 7 blue balls. One ball is selected at random. What is the probability of selecting a red ball? Enter a decimal or fraction.","ru":"В мешке 3 красных и 7 синих шаров. Один выбирается случайно. Вероятность красного? Введите дробь или десятичное число.","kk":"Қапта 3 қызыл және 7 көк шар бар. Біреуі кездейсоқ алынады. Қызылдың ықтималдығы қандай? Бөлшек не ондық сан енгізіңіз."}, F(3,3+7)),
    ("PV2-MIX-PSD-16", {"en":"In a group of 40 students, 24 are female. Of the female students, 10 play soccer. What is P(soccer | female)?","ru":"В группе 40 учеников, 24 девушки. Из девушек 10 играют в футбол. Найдите P(футбол | девушка).","kk":"Топта 40 оқушы, 24-і қыз. Қыздардың 10-ы футбол ойнайды. P(футбол | қыз) табыңыз."}, F(10,24)),
    ("PV2-MIX-GEO-01", {"en":"A rectangle has length 12 and width 7. What is its area?","ru":"Прямоугольник длиной 12 и шириной 7. Найдите площадь.","kk":"Ұзындығы 12, ені 7 тіктөртбұрыштың ауданын табыңыз."}, 12*7),
    ("PV2-MIX-GEO-02", {"en":"A rectangle has side lengths 5 and 9. What is its perimeter?","ru":"Стороны прямоугольника 5 и 9. Найдите периметр.","kk":"Тіктөртбұрыш қабырғалары 5 және 9. Периметрін табыңыз."}, 2*(5+9)),
    ("PV2-MIX-GEO-03", {"en":"A triangle has base 10 and height 7. What is its area?","ru":"Основание треугольника 10, высота к нему 7. Найдите площадь.","kk":"Үшбұрыш табаны 10, оған түсірілген биіктік 7. Ауданын табыңыз."}, F(10*7,2)),
    ("PV2-MIX-GEO-04", {"en":"A cube has side length 4. What is its total surface area?","ru":"Ребро куба 4. Найдите полную площадь поверхности.","kk":"Текшенің қыры 4. Толық бет ауданын табыңыз."}, 6*4**2),
    ("PV2-MIX-GEO-11", {"en":"The equation\n\nx^2+y^2-6x+4y-12=0\nrepresents a circle. What is its radius?","ru":"Уравнение x²+y²−6x+4y−12=0 задаёт окружность. Найдите радиус.","kk":"x²+y²−6x+4y−12=0 теңдеуі шеңберді береді. Радиусын табыңыз."}, isqrt(12+3**2+2**2)),
    ("PV2-MIX-GEO-12", {"en":"Two angles of a triangle are 50° and 60°. What is the third angle?","ru":"Два угла треугольника 50° и 60°. Найдите третий.","kk":"Үшбұрыштың екі бұрышы 50° және 60°. Үшіншісін табыңыз."}, f"{180-50-60}°"),
    ("PV2-MIX-GEO-13", {"en":"The two remote interior angles of a triangle are 35° and 65°. What is the corresponding exterior angle?","ru":"Два внутренних угла, не смежных с внешним углом треугольника, равны 35° и 65°. Найдите внешний угол.","kk":"Үшбұрыштың сыртқы бұрышымен сыбайлас емес екі ішкі бұрышы 35° және 65°. Сыртқы бұрышты табыңыз."}, f"{35+65}°"),
    ("PV2-MIX-GEO-14", {"en":"Two similar triangles have a scale factor of 3/2 from the smaller triangle to the larger triangle. A side of the smaller triangle has length 8. What is the corresponding side length of the larger triangle?","ru":"Коэффициент подобия от меньшего треугольника к большему равен 3/2. Сторона меньшего 8. Найдите соответствующую большую сторону.","kk":"Кіші үшбұрыштан үлкеніне ұқсастық коэффициенті 3/2. Кішінің қабырғасы 8. Сәйкес үлкен қабырғаны табыңыз."}, 8*F(3,2)),
    ("PV2-MIX-GEO-15", {"en":"A right triangle has legs 6 and 8. What is the hypotenuse?","ru":"Катеты прямоугольного треугольника 6 и 8. Найдите гипотенузу.","kk":"Тікбұрышты үшбұрыштың катеттері 6 және 8. Гипотенузасын табыңыз."}, isqrt(6**2+8**2)),
    ("PV2-MIX-GEO-17", {"en":"In a 30°-60°-90° triangle, the shortest side has length 5. What is the hypotenuse?","ru":"В треугольнике 30°–60°–90° короткий катет 5. Найдите гипотенузу.","kk":"30°–60°–90° үшбұрышының қысқа катеті 5. Гипотенузасын табыңыз."}, 2*5),
    ("PV2-MIX-GEO-18", {"en":"In a right triangle, relative to angle θ, the opposite side has length 6 and the hypotenuse has length 10. What is sin θ? Enter a fraction or decimal.","ru":"В прямоугольном треугольнике противолежащий θ катет 6, гипотенуза 10. Найдите sin θ. Введите дробь или десятичное число.","kk":"Тікбұрышты үшбұрышта θ-ға қарсы катет 6, гипотенуза 10. sin θ табыңыз. Бөлшек не ондық сан енгізіңіз."}, F(6,10)),
]

REFERENCE_TM = [
    ("PV2-TIMED-1-02", {"en":"A line passes through (1,4) and (5,12). What is the slope of the line?","ru":"Прямая проходит через (1,4) и (5,12). Найдите наклон.","kk":"Түзу (1,4) және (5,12) арқылы өтеді. Бұрыштық коэффициентін табыңыз."}, F(12-4,5-1)),
    ("PV2-TIMED-1-04", {"en":"Solve for x:\n\n\\begin{cases}\nx+y=11\\\\\nx-y=3\n\\end{cases}","ru":"Найдите x в системе x+y=11; x−y=3.","kk":"x+y=11; x−y=3 жүйесінде x табыңыз."}, F(11+3,2)),
    ("PV2-TIMED-1-07", {"en":"What is the larger solution of\n\nx^2-8x+15=0?","ru":"Найдите больший корень x²−8x+15=0.","kk":"x²−8x+15=0 теңдеуінің үлкен түбірін табыңыз."}, F(8+isqrt(64-60),2)),
    ("PV2-TIMED-1-09", {"en":"If\n\n3^{x}=27,\n\nwhat is x?","ru":"Если 3^x=27, найдите x.","kk":"3^x=27 болса, x табыңыз."}, 3),
    ("PV2-TIMED-1-11", {"en":"Solve:\n\n\\sqrt{x+1}=5","ru":"Решите √(x+1)=5.","kk":"√(x+1)=5 теңдеуін шешіңіз."}, 5**2-1),
    ("PV2-TIMED-1-13", {"en":"A jacket originally costs $150 and is discounted by 20%. What is the sale price, in dollars?","ru":"Куртка стоила $150. Скидка 20%. Найдите цену в долларах.","kk":"Күрте $150 тұрды. Жеңілдік 20%. Бағасын доллармен табыңыз."}, 150*F(80,100)),
    ("PV2-TIMED-1-16", {"en":"A right triangle has legs of lengths 9 and 12. What is the length of the hypotenuse?","ru":"Катеты прямоугольного треугольника 9 и 12. Найдите гипотенузу.","kk":"Тікбұрышты үшбұрыш катеттері 9 және 12. Гипотенузасын табыңыз."}, isqrt(9**2+12**2)),
    ("PV2-TIMED-1-19", {"en":"A circle is represented by\n\n(x-4)^2+(y+1)^2=49.\n\nWhat is its radius?","ru":"Окружность (x−4)²+(y+1)²=49. Найдите радиус.","kk":"(x−4)²+(y+1)²=49 шеңберінің радиусын табыңыз."}, isqrt(49)),
    ("PV2-TIMED-1-21", {"en":"For what value of k does\n\nx^2-10x+k=0\n\nhave exactly one real solution?","ru":"При каком k у x²−10x+k=0 ровно один действительный корень?","kk":"Қандай k кезінде x²−10x+k=0 теңдеуінің дәл бір нақты түбірі бар?"}, F(10**2,4)),
    ("PV2-TIMED-2-01", {"en":"For what value of a does\n\n(a-2)x+5=4x+5\n\nhave infinitely many solutions?","ru":"При каком a у (a−2)x+5=4x+5 бесконечно много решений?","kk":"Қандай a кезінде (a−2)x+5=4x+5 теңдеуінің шешімдері шексіз көп?"}, 4+2),
    ("PV2-TIMED-2-03", {"en":"For the system\n\n\\begin{cases}\n3x+2y=16\\\\\ny=x+2\n\\end{cases}\n\nwhat is the value of x?","ru":"В системе 3x+2y=16; y=x+2 найдите x.","kk":"3x+2y=16; y=x+2 жүйесінде x табыңыз."}, F(16-2*2,3+2)),
    ("PV2-TIMED-2-04", {"en":"A repair service charges a fixed fee of $65 plus $30 per hour. A customer can spend at most $245. What is the greatest whole number of hours the customer can purchase?","ru":"Ремонт стоит $65 фиксированно и $30 в час. Бюджет не более $245. Найдите максимальное целое число часов.","kk":"Жөндеу тұрақты $65 және сағатына $30 тұрады. Бюджет $245-тен аспайды. Ең үлкен бүтін сағат санын табыңыз."}, (245-65)//30),
    ("PV2-TIMED-2-05", {"en":"A linear function satisfies\n\nf(2)=7\n\nand\n\nf(5)=16.\n\nWhat is f(8)?","ru":"Линейная функция удовлетворяет f(2)=7 и f(5)=16. Найдите f(8).","kk":"Сызықтық функция f(2)=7 және f(5)=16 шарттарын қанағаттандырады. f(8) табыңыз."}, 16+F(16-7,5-2)*(8-5)),
    ("PV2-TIMED-2-08", {"en":"The roots of\n\nx^2-9x+14=0\n\nare 2 and r. What is r?","ru":"Корни x²−9x+14=0 равны 2 и r. Найдите r.","kk":"x²−9x+14=0 түбірлері 2 және r. r табыңыз."}, 9-2),
    ("PV2-TIMED-2-09", {"en":"If (x-2) is a factor of\n\nP(x)=x^3+kx^2-4x-8,\n\nwhat is the value of k?","ru":"Если (x−2) — множитель P(x)=x³+kx²−4x−8, найдите k.","kk":"(x−2) P(x)=x³+kx²−4x−8 көбейткіші болса, k табыңыз."}, F(8+4*2-2**3,2**2)),
    ("PV2-TIMED-2-12", {"en":"Solve:\n\n\\frac{x+1}{x-2}=2","ru":"Решите (x+1)/(x−2)=2.","kk":"(x+1)/(x−2)=2 теңдеуін шешіңіз."}, 5),
    ("PV2-TIMED-2-13", {"en":"Solve:\n\n\\sqrt{2x+3}=x","ru":"Решите √(2x+3)=x.","kk":"√(2x+3)=x теңдеуін шешіңіз."}, 3),
    ("PV2-TIMED-2-15", {"en":"A class of 20 students has an average score of 70. Another class of 30 students has an average score of 80. What is the average score of all 50 students combined?","ru":"В классе 20 учеников со средним баллом 70, в другом 30 со средним 80. Найдите средний балл всех 50 учеников.","kk":"20 оқушының орташа балы 70, басқа 30 оқушыныкі 80. Барлық 50 оқушының орташа балын табыңыз."}, F(20*70+30*80,50)),
    ("PV2-TIMED-2-16", {"en":"A bag contains 4 red balls and 6 blue balls. Two balls are drawn without replacement. What is the probability that both balls are red? Enter a fraction or decimal.","ru":"В мешке 4 красных и 6 синих шаров. Два выбирают без возвращения. Вероятность двух красных? Введите дробь или десятичное число.","kk":"Қапта 4 қызыл және 6 көк шар бар. Екеуі қайтарусыз алынады. Екі қызылдың ықтималдығы қандай? Бөлшек не ондық сан енгізіңіз."}, F(4,10)*F(3,9)),
    ("PV2-TIMED-2-18", {"en":"A quadratic model predicts a value of 27, while the observed value is 30. What is the residual observed - predicted?","ru":"Квадратичная модель предсказывает 27, наблюдаемое значение 30. Найдите остаток: наблюдаемое минус прогноз.","kk":"Квадраттық модель 27 болжайды, бақыланған мән 30. Қалдықты табыңыз: бақыланған минус болжам."}, 30-27),
    ("PV2-TIMED-2-19", {"en":"A right triangle with side lengths 6, 8, 10 is similar to a larger triangle whose hypotenuse is 15. What is the length corresponding to the side of length 8?","ru":"Прямоугольный треугольник со сторонами 6,8,10 подобен большему с гипотенузой 15. Найдите сторону, соответствующую 8.","kk":"6,8,10 қабырғалы тікбұрышты үшбұрыш гипотенузасы 15 болатын үлкен үшбұрышқа ұқсас. 8-ге сәйкес қабырғаны табыңыз."}, 8*F(15,10)),
]

# R8.2: author-side arithmetic/algorithm checks, transcribed from EN tasks.
# Do not execute code from the bank; these are fixed reference expressions.
CS_R82_NUMERIC = [
    ("CS-061", "A file contains 96 bits. How many bytes is that?", "How many bytes are in 136 bits?", 96//8, 136//8),
    ("CS-062", "What is the decimal value of binary 10101₂?", "Find the decimal value of 11001₂.", int('10101',2), int('11001',2)),
    ("CS-063", "A drive holds 3 MB. Given 1 MB = 1000 KB, how many KB fit?", "Using the same convention, how many KB are in 7 MB?", 3*1000, 7*1000),
    ("CS-064", "A 16×9 monochrome image uses 1 bit per pixel, without headers or row padding. How many bytes are needed?", "How many bytes does 24×5 use under the same conditions?", 16*9//8, 24*5//8),
    ("CS-065", "What does print(18 - 3 * 4 + 2) print?", "What does print(25 - 4 * 5 + 3) print?", 18-3*4+2, 25-4*5+3),
    ("CS-066", "What is b after this code?\na=3\nb=a+4\na=10", "After a=5; b=a*2; a=1, what is b?", (lambda a:a+4)(3), (lambda a:a*2)(5)),
    ("CS-067", "What does this code print?\nx=2\nfor i in range(4):\n    x=x+3\nprint(x)", "If x=5 and each of range(3) adds 4, what is x?", 2+sum(3 for i in range(4)), 5+sum(4 for i in range(3))),
    ("CS-068", "What does print(len('A B C')) print?", "What is len('7  8') with two spaces?", len('A B C'), len('7  8')),
    ("CS-069", "B2 contains 7 and C2 contains 120. Find =B2*C2 (cost in tenge).", "B2=9, C2=150. Evaluate the same formula.", 7*120, 9*150),
    ("CS-070", "A1:A5 contain 4,9,9,12,3. What is =COUNTIF(A1:A5,\">=9\")?", "B1:B4 contain 2,5,5,7. Find COUNTIF(B1:B4,\">5\").", sum(x>=9 for x in [4,9,9,12,3]), sum(x>5 for x in [2,5,5,7])),
    ("CS-071", "A1:A4 contain 2,8,5,10. Find =SUMIF(A1:A4,\">5\").", "For 3,6,6,1 find SUMIF(...,\">=6\").", sum(x for x in [2,8,5,10] if x>5), sum(x for x in [3,6,6,1] if x>=6)),
    ("CS-072", "C2 contains =A2+B2. Copy the formula to D2. A2=2, B2=5, C2=7. What number does D2 show?", "C3 has =A3+B3, B3=4, C3=9. What is D3 after copying?", 5+7, 4+9),
    ("CS-073", "For Boolean variables A,B, how many of the four combinations make A or B true?", "How many combinations of three Boolean variables make A or B or C true?", sum(a or b for a in [False,True] for b in [False,True]), sum(a or b or c for a in [False,True] for b in [False,True] for c in [False,True])),
    ("CS-074", "A lamp lights when exactly one of two switches is on. How many of the four states light it?", "Three switches: the lamp lights with exactly one on. How many states?", sum(a!=b for a in [0,1] for b in [0,1]), sum(a+b+c==1 for a in [0,1] for b in [0,1] for c in [0,1])),
    ("CS-075", "A box fits 6 parts. There are 41 parts. How many boxes can be filled completely?", "How many full groups of eight are in 59?", 41//6, 59//8),
    ("CS-076", "How many integers satisfy 3 <= x < 8?", "How many integers satisfy −2 <= x < 3?", len(range(3,8)), len(range(-2,3))),
    ("CS-081", "How many distinct values can be written with exactly two hexadecimal digits, including 00?", "How many values are representable by three hex digits, including 000?", 16**2, 16**3),
    ("CS-082", "Uncompressed mono audio: 8000 samples/s, 16 bits/sample, 3 seconds. How many bytes are used by samples alone?", "Mono, 4000 samples/s, 8 bits, 5 seconds. How many bytes?", 8000*16*3//8, 4000*8*5//8),
    ("CS-083", "What does print(sum([2,5,8,11,14,17][1:6:2])) print?", "Find sum([3,6,9,12,15][0:5:2]).", sum([2,5,8,11,14,17][1:6:2]), sum([3,6,9,12,15][0:5:2])),
    ("CS-084", "What does this code print?\na=[2,4]\nb=a\nb.append(9)\nprint(len(a))", "a=[1,2,3]; b=a.copy(); b.append(4). What is len(a)?", len([2,4]+[9]), len([1,2,3])),
    ("CS-085", "What does this code print?\ns=0\nfor x in [3,5,0,9]:\n    if x==0: break\n    s+=x\nprint(s)", "Same code for [4,6,2,0,8]. What is printed?", sum([3,5,0,9][: [3,5,0,9].index(0)]), sum([4,6,2,0,8][: [4,6,2,0,8].index(0)])),
    ("CS-086", "What does this code print?\ns=0\nfor x in [2,3,4,5]:\n    if x%2==0: continue\n    s+=x\nprint(s)", "Same code for [6,7,8,9,11]. What is printed?", sum(x for x in [2,3,4,5] if x%2), sum(x for x in [6,7,8,9,11] if x%2)),
    ("CS-087", "What does this code print?\ndef f(x): return x+3\ndef g(x): return 2*x\nprint(g(f(4)))", "For the same functions find f(g(6)).", (lambda x:2*x)((lambda x:x+3)(4)), (lambda x:x+3)((lambda x:2*x)(6))),
    ("CS-088", "Insert 3 at the start of sorted array [5,7,9,12], shifting elements one position right. How many existing elements must shift?", "Insert 6 at index 2 in [2,4,8,10,12]. How many elements shift?", len([5,7,9,12])-0, len([2,4,8,10,12])-2),
    ("CS-089", "C2 contains =$A2*B$1. Copy it to D3. A3=6, C1=4. What is D3?", "Copy the same C2 formula to E4. A4=7, D1=5. What is the result?", 6*4, 7*5),
    ("CS-090", "A1:A3 contain weights 2,3,5; B1:B3 contain scores 80,90,100. Find =SUMPRODUCT(A1:A3,B1:B3)/SUM(A1:A3).", "Weights 1,3; scores 60,100. Find the weighted mean.", sum(w*x for w,x in zip([2,3,5],[80,90,100]))//10, sum(w*x for w,x in zip([1,3],[60,100]))//4),
    ("CS-091", "For Boolean A,B, how many of the four combinations make not (A and B) true?", "How many combinations make not(A or B) true?", sum(not(a and b) for a in [0,1] for b in [0,1]), sum(not(a or b) for a in [0,1] for b in [0,1])),
    ("CS-092", "What does print(13 & 6) print in Python?", "What is 11 & 7?", 13&6, 11&7),
    ("CS-093", "Table scores has (score,passed): (90,1),(80,0),(79,1),(85,1). How many rows does SELECT * FROM scores WHERE score>=80 AND passed=1 return?", "For (80,1),(99,1),(80,0), how many rows pass the same filter?", sum(s>=80 and p==1 for s,p in [(90,1),(80,0),(79,1),(85,1)]), sum(s>=80 and p==1 for s,p in [(80,1),(99,1),(80,0)])),
    ("CS-094", "Table t has city: 'A','B','A',NULL,'C',NULL. What is SELECT COUNT(DISTINCT city) FROM t?", "For city: 'X','X',NULL,'Y','Y', find COUNT(DISTINCT city).", len({x for x in ['A','B','A',None,'C',None] if x is not None}), len({x for x in ['X','X',None,'Y','Y'] if x is not None})),
    ("CS-095", "Table orders has seller_id: 1,1,2,3,3,3. How many rows does SELECT seller_id FROM orders GROUP BY seller_id HAVING COUNT(*)>=2 return?", "For seller_id 4,4,5,5,6,7,7, how many groups pass the same HAVING?", sum(v>=2 for v in Counter([1,1,2,3,3,3]).values()), sum(v>=2 for v in Counter([4,4,5,5,6,7,7]).values())),
    ("CS-096", "Table pupils: id 1,2,3. Table results: pupil_id 1,1,3. How many rows does SELECT * FROM pupils p LEFT JOIN results r ON p.id=r.pupil_id return?", "Left ids 4,5; right pupil_ids 4,4,4. How many rows does LEFT JOIN return?", sum(max(1,[1,1,3].count(x)) for x in [1,2,3]), sum(max(1,[4,4,4].count(x)) for x in [4,5])),
]

def verify_cs_r82(qs):
    by_id = {q["id"]: q for q in qs}
    expected_ids = {f"CS-{i:03d}" for i in range(61, 101)}
    require(expected_ids <= by_id.keys(), "R8.2 IDs missing")
    require(sum(by_id[q]["grade"] == 6 for q in expected_ids) == 20, "R8.2 grade 6 balance")
    require(sum(by_id[q]["grade"] == 9 for q in expected_ids) == 20, "R8.2 grade 9 balance")
    for tag, stem, prompt, answer, transfer_answer in CS_R82_NUMERIC:
        q = by_id[tag]
        require(q["stem"]["en"] == stem, f"{tag}: R8.2 reference stem changed")
        require(q["pedagogy"]["transfer"]["prompt"]["en"] == prompt, f"{tag}: R8.2 reference transfer changed")
        require(F(q["answer"]) == F(answer), f"{tag}: R8.2 main reference mismatch")
        require(F(q["pedagogy"]["transfer"]["answer"]) == F(transfer_answer), f"{tag}: R8.2 transfer reference mismatch")
    require(sum("options_en" in by_id[tag] for tag in expected_ids) == 8, "R8.2 MCQ inventory")
    print(f"R8.2 author references: {2*len(CS_R82_NUMERIC)} numeric answers; 8 MCQs structurally checked")

def main():
    html = (ROOT / "simulator/index.html").read_text(encoding="utf-8")
    docker = (ROOT / "simulator/Dockerfile").read_text(encoding="utf-8")
    source = re.search(r"const sources=({[\s\S]*?});", html)
    require(source is not None, "missing simulator sources")
    entries = re.findall(r'(\w+):\["([^"]+)","([^"]+\.json)",\s*(\d+)\]', source.group(1))
    require(len(entries) == 14, "unexpected source count")
    require(len({e[0] for e in entries}) == len(entries), "duplicate source id")
    require(len({e[2] for e in entries}) == len(entries), "duplicate source file")
    ids = set()
    all_items = []
    metrics = Counter()
    for bank_id, label, filename, count in entries:
        require("practice/question_bank/" + filename in docker, f"{filename}: absent from Docker")
        bank = json.loads((BANK / filename).read_text(encoding="utf-8"))
        qs = bank["questions"]
        all_items.extend(qs)
        require(len(qs) == int(count), f"{filename}: source count mismatch")
        require(bank["status"] == "candidate", f"{filename}: unexpected status")
        for q in qs:
            tag = q["id"]
            require(nonempty(tag) and tag not in ids, f"{tag}: duplicate or invalid ID")
            ids.add(tag)
            require(nonempty(q.get("stem_en")) or nonempty(q.get("passage_en")) or nonempty(q.get("stem", {}).get("en")), f"{tag}: absent stem")
            explanation = q.get("explanation", {})
            require(any(nonempty(explanation.get(l)) for l in LANGS), f"{tag}: absent explanation")
            for l in LANGS:
                metrics[l] += int(nonempty(explanation.get(l)))
            metrics["trilingual"] += int(localized(explanation))
            require(nonempty(str(q.get("answer", q.get("answer_en", "")))), f"{tag}: missing answer")
            opts = q.get("options_en")
            if "choice_order_policy" in q:
                require(q["choice_order_policy"] == "profile_permute_v1" and isinstance(opts,list) and len(opts) in (2,4) and q.get("pedagogy"), f"{tag}: invalid choice-order pilot")
                metrics["choice_order_pilot"] += 1
            if opts is not None:
                require(2 <= len(opts) <= 4 and all(nonempty(x) for x in opts) and len(set(opts)) == len(opts), f"{tag}: invalid options")
                key = q.get("key")
                require(key in list("ABCD"[:len(opts)]), f"{tag}: invalid key")
                require(opts["ABCD".index(key)] == q.get("answer_en"), f"{tag}: answer/key mismatch")
                if "options_localized" in q:
                    ol = q["options_localized"]
                    require(len(ol) == len(opts) and all(localized(x) for x in ol), f"{tag}: localized option count/fields")
                    require([x["en"] for x in ol] == opts, f"{tag}: English option mapping")
            p = q.get("pedagogy")
            if p is not None:
                require(p["version"] == "extra/1", f"{tag}: EXTRA version")
                require(all(localized(p.get(f)) for f in ("concept", "hint", "check", "trap", "alternative")), f"{tag}: EXTRA explanation fields")
                require(len(p.get("steps", [])) >= 3 and all(localized(s) for s in p["steps"]), f"{tag}: EXTRA steps")
                transfer = p.get("transfer", {})
                require(localized(transfer.get("prompt")) and localized(transfer.get("solution")) and nonempty(str(transfer.get("answer", ""))), f"{tag}: EXTRA transfer")
                if opts is not None:
                    reasons = p.get("option_rationales", {})
                    require(set(reasons) == set(opts) and all(localized(x) for x in reasons.values()), f"{tag}: EXTRA option rationales")
                trace = p.get("trace")
                if trace is not None:
                    require(localized(trace.get("title")), f"{tag}: trace title")
                    cols = trace.get("columns", [])
                    rows = trace.get("rows", [])
                    require(len(cols) >= 2 and all(localized(c) for c in cols), f"{tag}: trace columns")
                    require(len(rows) >= 2 and all(len(row) == len(cols) and all(nonempty(c) for c in row) for row in rows), f"{tag}: trace rows")
                    metrics["trace"] += 1
                graph = p.get("graph")
                if graph is not None:
                    require(localized(graph.get("title")), f"{tag}: graph title")
                    bounds = [graph[k] for k in ("xMin", "xMax", "yMin", "yMax", "initialX")]
                    require(all(isinstance(v, (int, float)) and -100 <= v <= 100 for v in bounds), f"{tag}: graph bounds")
                    require(0 < graph["xMax"] - graph["xMin"] <= 100 and 0 < graph["yMax"] - graph["yMin"] <= 100, f"{tag}: graph range")
                    require(graph["xMin"] <= graph["initialX"] <= graph["xMax"], f"{tag}: graph cursor")
                    curves = graph["curves"]
                    require(1 <= len(curves) <= 3 and all(nonempty(c["label"]) and len(c["coefficients"]) == 3 and all(isinstance(v, (int, float)) and -100 <= v <= 100 for v in c["coefficients"]) for c in curves), f"{tag}: graph curves")
                    metrics["graph"] += 1
                triangle = p.get("triangle")
                if triangle is not None:
                    require(localized(triangle.get("title")), f"{tag}: triangle title")
                    require(0 < triangle["opposite"] < triangle["hypotenuse"] <= 100, f"{tag}: triangle sides")
                    metrics["triangle"] += 1
                metrics["extra"] += 1
        if bank_id == "cs":
            grades = Counter(q.get("grade") for q in qs)
            require(grades[6] == grades[9] and sum(grades.values()) == len(qs), "CS grade balance")
            require(all(localized(q["explanation"]) and localized(q["stem"]) for q in qs), "CS localization")
            require(len(qs) >= 100 and all(q.get("pedagogy") is not None for q in qs), "CS EXTRA closure regression")
            verify_cs_r82(qs)
        if bank_id in ("dm", "da", "dv"):
            require(all(localized(q["explanation"]) and localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in qs), "math diagnostic/algebra localization regression")
        if bank_id == "dm":
            require(len(qs) == 120 and all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in qs), "R3C Math Diagnostic complete H1-H3 regression")
            r3c_psd = [q for q in qs if q["id"].startswith("D1-PSD-")]
            require(len(r3c_psd) == 35 and all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in r3c_psd), "R3C Diagnostic PSD H1-H3 regression")
            r3c_adv_alg = [q for q in qs if q["id"].startswith(("D1-ADV-", "D1-ALG-"))]
            require(len(r3c_adv_alg) == 65 and all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in r3c_adv_alg), "R3C Advanced and Algebra H1-H3 regression")
            r3c1 = {f"D1-ADV-{topic:02d}-Q{n}" for topic in (1, 2, 3, 4) for n in range(1, 6)}
            require(len(r3c1) == 20 and r3c1 <= {q["id"] for q in qs if len(q.get("pedagogy", {}).get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"])}, "R3C.1 Math Diagnostic individual H1-H3 regression")
            r83a = {f"D1-ADV-{topic:02d}-Q{n}" for topic in (1, 2) for n in range(1, 6)}
            require(r83a <= {q["id"] for q in qs if q.get("pedagogy")}, "R8.3A advanced-expression and quadratic EXTRA regression")
            require(sum(q.get("pedagogy") is not None for q in qs) == 120, "R8.3E full D1 diagnostic EXTRA closure")
            r83b1 = {f"D1-ADV-{topic:02d}-Q{n}" for topic in (3, 4, 5) for n in range(1, 6)}
            require(r83b1 <= {q["id"] for q in qs if q.get("pedagogy")}, "R8.3B1 polynomial/exponential/rational EXTRA regression")
            advanced = [q for q in qs if q["id"].startswith("D1-ADV-")]
            require(len(advanced) == 45 and all(q.get("pedagogy") for q in advanced), "R8.3B Advanced Math EXTRA closure")
            algebra = [q for q in qs if q["id"].startswith("D1-ALG-")]
            require(len(algebra) == 20 and all(q.get("pedagogy") for q in algebra), "R8.3C Algebra diagnostic EXTRA closure")
            r83d1 = {f"D1-PSD-{topic:02d}-Q{n}" for topic in (1, 2, 3) for n in range(1, 6)}
            require(r83d1 <= {q["id"] for q in qs if q.get("pedagogy")}, "R8.3D1 ratio, percent and statistics EXTRA regression")
            r83d2 = {f"D1-PSD-{topic:02d}-Q{n}" for topic in (4, 5) for n in range(1, 6)}
            require(r83d2 <= {q["id"] for q in qs if q.get("pedagogy")}, "R8.3D2 model and probability EXTRA regression")
            psd = [q for q in qs if q["id"].startswith("D1-PSD-")]
            require(len(psd) == 35 and all(q.get("pedagogy") for q in psd), "R8.3D PSD diagnostic EXTRA closure")
            geo = [q for q in qs if q["id"].startswith("D1-GEO-")]
            require(len(geo) == 20 and all(q.get("pedagogy") for q in geo), "R8.3E geometry diagnostic EXTRA closure")
        if bank_id == "fm":
            require(all(q.get("pedagogy") is not None for q in qs), "Foundation EXTRA regression")
            verify_foundation(qs)
        if bank_id == "dv":
            equivalent = [q for q in qs if "equivalent_expressions" in q["id"]]
            require(len(equivalent) == 20 and all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in equivalent), "Equivalent Expressions H1-H3 regression")
            for topic in ("absolute_value", "quadratics", "polynomial_functions", "exponential_functions", "rational_expressions_equations", "radicals_and_radical_equations", "nonlinear_functions", "nonlinear_equations_systems"):
                group = [q for q in qs if f"-{topic}-" in q["id"]]
                require(len(group) == 20 and all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in group), f"{topic} H1-H3 regression")
            translated = [q for q in qs if localized(q["explanation"])]
            require(len(translated) == 180, "Advanced Math localization regression")
            require(all(localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in translated), "Advanced Math localized stem/options")
        if bank_id == "dp":
            translated = [q for q in qs if localized(q["explanation"])]
            require(len(translated) == 140, "Data Analysis localization regression")
            require(all(localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in translated), "Data Analysis localized stem/options")
        if bank_id == "dp":
            verify_numeric_drills(qs, REFERENCE_DP, "Data Analysis")
        if bank_id == "dg":
            for topic in ("area_volume", "circles", "lines_angles_triangles", "right_triangles_trigonometry"):
                group = [q for q in qs if f"-{topic}-" in q["id"]]
                require(len(group) == 20 and all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in group), f"{topic} H1-H3 regression")
            require(all(localized(q["explanation"]) and localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in qs), "Geometry localization regression")
            verify_numeric_drills(qs, REFERENCE_DG, "Geometry")
        if bank_id in ("mm", "tm"):
            require(all(localized(q["explanation"]) and localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in qs), "Mixed/Timed localization regression")
            verify_numeric_drills(qs, REFERENCE_MM if bank_id == "mm" else REFERENCE_TM, bank_id)
        if bank_id == "mm":
            require(all(q.get("pedagogy", {}).get("version") == "extra/1" for q in qs), "Mixed Math EXTRA closure regression")
            require(all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in qs), "Mixed Math progressive hints regression")
        if bank_id == "tm":
            require(all(q.get("pedagogy", {}).get("version") == "extra/1" for q in qs), "Timed Math EXTRA closure regression")
            require(all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in qs), "Timed Math progressive hints regression")
        if bank_id == "sm":
            require(all(q.get("pedagogy", {}).get("version") == "extra/1" for q in qs), "SAT Math EXTRA closure regression")
            require(all(len(q["pedagogy"].get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in qs), "SAT Math progressive hints regression")
        if bank_id == "de":
            require(all(localized(q["explanation"]) for q in qs), "English diagnostic localization regression")
        if bank_id == "pi":
            require(all(localized(q["explanation"]) for q in qs), "pilot localization regression")
        print(f"{bank_id}: {len(qs)} candidate items")
    require(len(ids) == 1301, "admitted inventory regression")
    require(metrics["choice_order_pilot"] == 124, "choice-order pilot inventory regression")
    audit_duplicates(all_items)
    require(metrics["trilingual"] == len(ids), "trilingual coverage regression")
    require(metrics["extra"] == len(ids), "EXTRA coverage regression")
    require(all(len(q.get("pedagogy", {}).get("progressive_hints", [])) == 3 and all(localized(h) for h in q["pedagogy"]["progressive_hints"]) for q in all_items), "R3-RQ complete canonical H1-H3 coverage regression")
    for q in all_items:
        for lang in LANGS:
            require(len({h[lang].strip() for h in q["pedagogy"]["progressive_hints"]}) == 3, f"{q['id']}/{lang}: repeated progressive hint level")
    require(metrics["trace"] >= 14, "trace coverage regression")
    require(metrics["graph"] >= 23, "graph coverage regression")
    require(metrics["triangle"] >= 5, "triangle coverage regression")
    print(f"PASS: {len(ids)} unique IDs; language fields and EXTRA: {dict(metrics)}")
    print("NOT COVERED: independent correctness, translation quality, near duplicates, mastery or official SAT score.")

if __name__ == "__main__":
    main()
