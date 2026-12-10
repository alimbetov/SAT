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
        if bank_id in ("dm", "da", "dv"):
            require(all(localized(q["explanation"]) and localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in qs), "math diagnostic/algebra localization regression")
        if bank_id == "fm":
            require(all(q.get("pedagogy") is not None for q in qs), "Foundation EXTRA regression")
            verify_foundation(qs)
        if bank_id == "dv":
            translated = [q for q in qs if localized(q["explanation"])]
            require(len(translated) == 180, "Advanced Math localization regression")
            require(all(localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in translated), "Advanced Math localized stem/options")
        if bank_id == "dp":
            translated = [q for q in qs if localized(q["explanation"])]
            require(len(translated) >= 20, "Data Analysis localization regression")
            require(all(localized(q["stem"]) and (q.get("options_en") is None or all(localized(o) for o in q["options_localized"])) for q in translated), "Data Analysis localized stem/options")
        if bank_id == "de":
            require(all(localized(q["explanation"]) for q in qs), "English diagnostic localization regression")
        if bank_id == "pi":
            require(all(localized(q["explanation"]) for q in qs), "pilot localization regression")
        print(f"{bank_id}: {len(qs)} candidate items")
    require(len(ids) >= 1109, "inventory regression")
    audit_duplicates(all_items)
    require(metrics["trilingual"] >= 785, "trilingual coverage regression")
    require(metrics["extra"] >= 93, "EXTRA coverage regression")
    require(metrics["trace"] >= 9, "trace coverage regression")
    require(metrics["graph"] >= 4, "graph coverage regression")
    require(metrics["triangle"] >= 1, "triangle coverage regression")
    print(f"PASS: {len(ids)} unique IDs; language fields and EXTRA: {dict(metrics)}")
    print("NOT COVERED: independent correctness, translation quality, near duplicates, mastery or official SAT score.")

if __name__ == "__main__":
    main()
