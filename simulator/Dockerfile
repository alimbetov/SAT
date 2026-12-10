FROM python:3.12-slim
WORKDIR /srv/sat
COPY simulator/index.html ./simulator/index.html
COPY practice/question_bank/r13_1_math_foundation.json practice/question_bank/r13_2_sat_math.json practice/question_bank/r13_3_english_foundation.json practice/question_bank/r13_4_sat_reading_writing.json practice/question_bank/computer_science_foundation.json practice/question_bank/canonical_legacy_math_d1.json practice/question_bank/canonical_legacy_english_d1.json practice/question_bank/canonical_legacy_math_mixed.json practice/question_bank/canonical_legacy_drills_algebra.json practice/question_bank/canonical_legacy_drills_advanced.json practice/question_bank/canonical_legacy_drills_psd.json practice/question_bank/canonical_legacy_drills_geo.json practice/question_bank/canonical_legacy_timed_math.json practice/question_bank/canonical_legacy_diagnostic_pilot.json ./practice/question_bank/
USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/simulator/', timeout=2).close()"]
CMD ["python", "-m", "http.server", "8080", "--bind", "0.0.0.0", "--directory", "/srv/sat"]
