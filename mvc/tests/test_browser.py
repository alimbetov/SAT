"""Actual packaged MVC application browser acceptance; PostgreSQL required."""
import os
import re
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("ACADEMY_BASE_URL", "http://127.0.0.1:8080")
EVIDENCE = Path(__file__).resolve().parents[1] / "target" / "browser-evidence"


class BrowserAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()
        EVIDENCE.mkdir(parents=True, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 900})
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def tearDown(self):
        try:
            self.page.screenshot(path=str(EVIDENCE / (self._testMethodName + ".png")), full_page=True)
            self.assertEqual([], self.errors, "Uncaught browser errors")
        finally:
            self.context.close()

    def visit(self, path):
        response = self.page.goto(BASE + path)
        self.assertEqual(200, response.status)

    def labs(self, lang="en"):
        self.visit("/labs?lang=" + lang)
        expect(self.page.locator(".lab-panel")).to_have_count(12)
        expect(self.page.locator("#regressionLab")).to_have_count(1)

    def panel(self, title):
        return self.page.locator(".lab-panel").filter(has=self.page.get_by_role("heading", name=title, exact=True))

    def slider(self, panel, index, value):
        # Native range inputs: change value and dispatch the input event.
        panel.locator("input[type=range]").nth(index).evaluate("(e,v) => {e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}));}", value)

    def answer(self, path, value):
        self.visit(path)
        form = self.page.locator('form').filter(has=self.page.locator('input[name=submission]'))
        expect(self.page.locator("#extraLesson")).to_have_count(0)
        options = form.locator('input[type=radio][name=answer]')
        if options.count():
            options.locator("xpath=..").filter(has_text=value).first.click()
        else:
            form.locator('input[name=answer]').fill(value)
        form.locator('button[type=submit]').click()
        expect(self.page.locator("#extraLesson")).to_be_visible()

    def test_external_sat_resources_localized(self):
        for lang, title in [("ru", "Дополнительные ресурсы SAT"), ("kk", "Қосымша SAT ресурстары"), ("en", "Additional SAT resources")]:
            for path in ["/?lang=" + lang, "/learn/fm/1?lang=" + lang]:
                self.visit(path)
                expect(self.page.locator("#satResourcesTitle")).to_have_text(title)
                for selector, href in [("#khanAcademyLink", "https://www.khanacademy.org/test-prep"), ("#bluebookLink", "https://satsuite.collegeboard.org/practice/bluebook")]:
                    link = self.page.locator(selector)
                    expect(link).to_be_visible()
                    expect(link).to_have_attribute("href", href)
                    expect(link).to_have_attribute("target", "_blank")
                    expect(link).to_have_attribute("rel", "noopener noreferrer")

    def test_design_recall_draft_persistence_and_locale_isolation(self):
        self.answer("/learn/ef/96?lang=en", "few")
        url = self.page.url
        self.page.locator("#activeRecall summary").click()
        self.page.locator("#recallDraft").fill("Countable nouns take a few.")
        self.page.get_by_role("button", name="Save draft").click()
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#recallSaved")).to_have_text("Draft saved on server.")
        self.page.evaluate("localStorage.clear()")
        self.page.reload()
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#recallDraft")).to_have_value("Countable nouns take a few.")
        self.visit("/memory?lang=en")
        expect(self.page.locator("#memoryDraftList a")).to_have_count(1)
        self.page.locator("#memoryDraftList a").click()
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#recallDraft")).to_have_value("Countable nouns take a few.")
        self.page.get_by_role("button", name="Delete draft").click()
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#recallDraft")).to_have_value("")
        self.assertEqual(url, self.page.url)

    def test_design_visual_memory_and_recall_mobile(self):
        self.page.set_viewport_size({"width": 320, "height": 760})
        self.answer("/learn/ef/96?lang=en", "few")
        expect(self.page.locator("#lessonPath [aria-current=step]")).to_contain_text("2")
        self.page.locator("#memoryAnchor summary").focus()
        self.page.keyboard.press("Enter")
        expect(self.page.locator("#memoryDiagram .ka-diagram-cell")).to_have_count(2)
        expect(self.page.locator("#memoryDiagram")).to_be_visible()
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#memoryAnchor")).not_to_have_attribute("open", "")
        self.page.locator("#recallDraft").fill("Countable nouns take a few.")
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 320)
        self.page.locator("#memoryAnchor summary").click()
        expect(self.page.locator("#activeRecall")).not_to_have_attribute("open", "")
        expect(self.page.locator("#memoryDiagram")).to_be_visible()

    def test_ux_progressive_solution_and_context_lab(self):
        self.answer("/learn/fm/1?lang=en", "0")
        expect(self.page.locator("#submittedAnswer")).to_have_text("0")
        expect(self.page.locator("#expectedAnswer")).to_have_text("7/8")
        steps = self.page.locator("#extraSteps > li")
        self.assertGreater(steps.count(), 1)
        expect(self.page.locator("#extraSteps > li:visible")).to_have_count(1)
        self.page.locator("#lessonNext").click()
        expect(self.page.locator("#extraSteps > li:visible")).to_have_count(2)
        self.page.locator("#lessonAll").click()
        expect(self.page.locator("#extraSteps > li:visible")).to_have_count(steps.count())
        self.page.locator("#contextLabLink").click()
        expect(self.page.locator("#fractionLab")).to_be_focused()
        foreign = self.browser.new_context()
        try:
            p = foreign.new_page()
            self.assertEqual(404, p.goto(self.page.url).status)
        finally:
            foreign.close()
        self.page.locator("#returnToLesson").click()
        expect(self.page.locator("#submittedAnswer")).to_have_text("0")
        expect(self.page.locator("#transferForm")).to_be_visible()

    def test_design_galaxy_evidence_routes_and_mobile(self):
        self.page.set_viewport_size({"width": 320, "height": 780})
        for lang in ("ru", "kk", "en"):
            self.visit("/galaxy?lang=" + lang)
            expect(self.page.locator(".galaxy-route")).to_have_count(15)
            expect(self.page.locator(".galaxy-node[data-state=new]")).to_have_count(60)
            self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 320)
        self.answer("/learn/fm/1?lang=en", "7/8")
        self.visit("/galaxy?lang=en&subject=math")
        expect(self.page.locator(".galaxy-route")).to_have_count(5)
        node = self.page.locator('.galaxy-node[data-skill="fractions"]')
        expect(node).to_have_attribute("data-state", "insufficient")
        expect(node).to_contain_text("Independent correct: 1/1")
        expect(self.page.locator(".galaxy-node a")).to_have_count(20)
        self.page.locator("#galaxyFilters select").select_option("cs")
        self.page.locator("#galaxyFilters button").click()
        expect(self.page.locator('.galaxy-route[data-route="cs"]')).to_be_visible()
        expect(self.page.locator(".galaxy-node[data-state=new]")).to_have_count(20)

    def test_ux_knowledge_map_filters_and_evidence(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        for lang in ("ru", "kk", "en"):
            self.visit("/knowledge?lang=" + lang + "&view=started")
            expect(self.page.locator("#topicStarted")).to_have_text("0")
            expect(self.page.locator("#emptySkills")).to_be_visible()
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.answer("/learn/fm/1?lang=en", "7/8")
        self.visit("/knowledge?lang=en&view=started")
        expect(self.page.locator("#topicStarted")).to_have_text("1")
        expect(self.page.locator("#skillMap .skill-card")).to_have_count(1)
        expect(self.page.locator("#skillMap .skill-card")).to_contain_text("1 / 1")
        self.page.locator("#knowledgeFilters select[name=subject]").select_option("english")
        self.page.locator("#knowledgeFilters button").click()
        expect(self.page.locator("#emptySkills")).to_be_visible()
        self.visit("/knowledge?lang=en&view=new&subject=math")
        expect(self.page.locator("#skillMap .skill-card").first).to_be_visible()
        expect(self.page.locator("#skillMap progress")).to_have_count(0)

    def test_ux_onboarding_draft_and_isolation(self):
        self.visit("/?lang=en")
        expect(self.page.locator("#firstStart")).to_be_visible()
        self.page.locator("#firstStart button[value=junior]").click()
        expect(self.page.locator("#firstStart")).to_have_count(0)
        self.page.locator("#continueLearning").click()
        field = self.page.locator("#mainAnswerForm input[name=answer]")
        field.fill("3/8")
        self.page.reload()
        expect(field).to_have_value("3/8")
        other = self.browser.new_context()
        try:
            page = other.new_page()
            page.goto(BASE + "/learn/fm/1?lang=en")
            expect(page.locator("#mainAnswerForm input[name=answer]")).to_have_value("")
        finally:
            other.close()
        self.page.locator("#mainAnswerForm button[type=submit]").click()
        expect(self.page.locator("#submittedAnswer")).to_have_text("3/8")
        self.visit("/learn/fm/1?lang=en")
        expect(self.page.locator("#mainAnswerForm input[name=answer]")).to_have_value("")

    def test_ux_dashboard_start_and_resume(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        for lang in ("ru", "kk", "en"):
            self.visit("/?lang=" + lang)
            action = self.page.locator("#continueLearning")
            expect(action).to_have_attribute("data-kind", "start")
            expect(action).to_be_visible()
            expect(self.page.locator("#allTopics .tile").first).not_to_be_visible()
            expect(self.page.locator("#subjectMath")).to_be_visible()
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.page.locator("#learningSettings summary").click()
        self.page.locator("#learningSettings select").select_option("senior")
        self.page.locator("#learningSettings button").click()
        expect(self.page.locator("#subjectMath")).to_have_attribute("href", re.compile("/learn/dm/1"))
        self.page.locator("#learningSettings summary").click()
        self.page.locator("#learningSettings select").select_option("junior")
        self.page.locator("#learningSettings button").click()
        expect(self.page.locator("#subjectMath")).to_have_attribute("href", re.compile("/learn/fm/1"))
        self.page.locator("#continueLearning").click()
        form = self.page.locator("#mainAnswerForm")
        options = form.locator("input[type=radio]")
        if options.count():
            options.first.check()
        else:
            form.locator("input[name=answer]").fill("0")
        form.locator("button[type=submit]").click()
        expect(self.page.locator("#result")).to_be_visible()
        self.visit("/?lang=en")
        expect(self.page.locator("#continueLearning")).to_have_attribute("data-kind", "finish")
        self.page.locator("#continueLearning").click()
        expect(self.page.locator("#transferForm")).to_be_visible()
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_ux_answer_first_and_optional_help(self):
        for lang in ("ru", "kk", "en"):
            for width in (390, 1280):
                self.page.set_viewport_size({"width": width, "height": 844})
                self.visit("/learn/fm/1?lang=" + lang)
                form = self.page.locator("#mainAnswerForm")
                tutor = self.page.locator("#qTutor")
                expect(form).to_be_visible()
                expect(tutor).to_be_visible()
                self.assertTrue(form.evaluate("(e) => Boolean(e.compareDocumentPosition(document.getElementById('qTutor')) & Node.DOCUMENT_POSITION_FOLLOWING)"))
                expect(self.page.locator(".tutor-settings")).not_to_have_attribute("open", "")
                expect(self.page.locator(".guided-settings")).not_to_have_attribute("open", "")
                expect(self.page.locator("#guidedOpen")).not_to_be_visible()
                expect(self.page.locator("#extraLesson")).to_have_count(0)
                self.page.locator(".guided-settings summary").click()
                expect(self.page.locator("#guidedOpen")).to_be_visible()
                self.page.locator(".guided-settings summary").click()
                expect(self.page.locator("#guidedOpen")).not_to_be_visible()
                self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_fraction_lab_four_operations(self):
        self.labs()
        lab=self.page.locator("#fractionLab")
        for op,answer in [("add","7/8"),("subtract","5/8"),("multiply","3/32"),("divide","6/1")]:
            lab.locator("select").select_option(op)
            for _ in range(3): lab.get_by_role("button",name="Next step").click()
            expect(lab.locator("ol")).to_contain_text(answer)
        lab.locator("input").nth(2).fill("0")
        expect(lab).to_contain_text("Division by zero is undefined")

    def test_guided_equation_lab_exact_steps(self):
        self.labs()
        p=self.page.locator("#equationLab")
        expect(p.locator("ol li")).to_have_count(0)
        for _ in range(4): p.get_by_role("button",name="Next step").click()
        expect(p.locator("ol")).to_contain_text("x = 5")
        expect(p.locator("ol")).to_contain_text("22 = 22")
        p.locator("input").nth(2).fill("3")
        for _ in range(3): p.get_by_role("button",name="Next step").click()
        expect(p.locator("ol")).to_contain_text("No solution")
        p.locator("input").nth(3).fill("7")
        for _ in range(3): p.get_by_role("button",name="Next step").click()
        expect(p.locator("ol")).to_contain_text("infinitely many solutions")

    def test_five_math_labs(self):
        self.labs()
        p = self.panel("Linear equation")
        expect(p.locator(".lab-output")).to_contain_text("x = 5")
        self.slider(p, 0, 0)
        expect(p.locator(".lab-output")).to_contain_text("no solution")
        self.slider(p, 2, 4)
        expect(p.locator(".lab-output")).to_contain_text("all x")
        p = self.panel("Quadratic function")
        expect(p.locator(".lab-output")).to_contain_text("D = 16")
        before = p.locator("svg path").get_attribute("d")
        self.slider(p, 0, 0)
        expect(p.locator(".lab-output")).to_contain_text("Linear or constant")
        self.assertNotEqual(before, p.locator("svg path").get_attribute("d"))
        p = self.panel("Right triangle")
        before = p.locator("polygon").get_attribute("points")
        self.slider(p, 1, 60)
        expect(p.locator(".lab-output")).to_contain_text("sin θ = 0.866")
        self.assertNotEqual(before, p.locator("polygon").get_attribute("points"))
        p = self.panel("Probability: two dice")
        expect(p.locator(".match")).to_have_count(6)
        self.slider(p, 0, 2)
        expect(p.locator(".match")).to_have_count(1)
        expect(p.locator(".lab-output")).to_contain_text("1/36")
        p = self.panel("Mean and median")
        self.slider(p, 0, 10)
        expect(p.locator(".lab-output")).to_contain_text("Mean = 7")
        expect(p.locator(".lab-output")).to_contain_text("Median = 7")

    def test_regression_lab_fit_and_manual_mode(self):
        self.labs()
        p = self.page.locator("#regressionLab")
        expect(p).to_be_visible()
        self.slider(p, 0, 0)
        self.slider(p, 1, 0)
        output = p.locator(".lab-output")
        def sse():
            return float(re.search(r"SSE = ([0-9.]+)", output.inner_text()).group(1))
        bad = sse()
        p.get_by_role("button", name="Least-squares line").click()
        best = sse()
        self.assertLess(best, bad)
        self.slider(p, 0, 4)
        self.assertGreater(sse(), best)
        expect(p.locator("svg circle")).to_have_count(7)

    def test_four_cs_labs(self):
        self.labs()
        p = self.panel("Bubble Sort")
        next_button = p.get_by_role("button", name="Step", exact=True)
        for _ in range(21):
            next_button.click()
        expect(next_button).to_be_disabled()
        expect(p.locator(".array-values span")).to_have_text(["1", "3", "5", "7", "8"])
        p.get_by_role("button", name="Restart", exact=True).click()
        expect(p.locator(".array-values span")).to_have_text(["7", "3", "5", "1", "8"])
        p = self.panel("Binary Search")
        expect(p.locator(".lab-output")).to_contain_text("Found")
        self.slider(p, 0, 2)
        next_button = p.get_by_role("button", name="Step", exact=True)
        for _ in range(6):
            if next_button.is_disabled():
                break
            next_button.click()
        expect(next_button).to_be_disabled()
        expect(p.locator(".lab-output")).to_contain_text("Not found")
        for title, add, remove, expected in [
            ("Stack · LIFO", "push", "pop", "9"),
            ("Queue · FIFO", "enqueue", "dequeue", "7")
        ]:
            p = self.panel(title)
            p.get_by_role("button", name=add, exact=True).click()
            p.locator("input[type=number]").fill("9")
            p.get_by_role("button", name=add, exact=True).click()
            p.get_by_role("button", name=remove, exact=True).click()
            expect(p.locator(".lab-output")).to_have_text("Removed: " + expected)
            p.locator("input[type=number]").fill("")
            p.get_by_role("button", name=add, exact=True).click()
            expect(p.locator(".lab-output")).to_contain_text("Use 0–99")
            p.get_by_role("button", name="Clear", exact=True).click()
            p.get_by_role("button", name=remove, exact=True).click()
            expect(p.locator(".lab-output")).to_have_text("Empty")

    def test_mobile_and_trilingual_labs(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        for lang, title in [("ru", "Линейное уравнение"), ("kk", "Сызықтық теңдеу"), ("en", "Linear equation")]:
            self.labs(lang)
            expect(self.panel(title)).to_be_visible()
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), lang)

    def test_extra_graph_triangle_trace(self):
        self.answer("/learn/fm/25?lang=en", "6")
        p = self.page.locator("#extraGraph")
        expect(p.locator("svg").first).to_be_visible()
        before = p.locator(".graph-values").inner_text()
        p.locator("input").evaluate("(e) => {e.value=e.value===e.min?e.max:e.min;e.dispatchEvent(new Event('input',{bubbles:true}));}")
        self.assertNotEqual(before, p.locator(".graph-values").inner_text())
        self.answer("/learn/dm/111?lang=en", "5")
        p = self.page.locator("#extraTriangle")
        expect(p.locator("polygon")).to_be_visible()
        self.slider(p, 0, 60)
        expect(p.locator(".triangle-values")).to_contain_text("60°")
        self.answer("/learn/cs/3?lang=en", "11")
        p = self.page.locator("#extraTrace")
        expect(p.locator("tbody tr")).to_have_count(1)
        p.get_by_role("button", name="Next step", exact=True).click()
        expect(p.locator("tbody tr")).to_have_count(2)
        p.get_by_role("button", name="Restart", exact=True).click()
        expect(p.locator("tbody tr")).to_have_count(1)

    def test_real_mission_hint_and_reserve_navigation(self):
        self.visit("/?lang=en")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        mission = self.page.locator('form').filter(has=self.page.locator('select[name=goal]'))
        mission.locator("select").select_option("10")
        mission.locator("button").click()
        expect(self.page.locator("#missionCount")).to_have_text("0/10")
        self.visit("/learn/fm/1?lang=en")
        self.page.locator("#hintNext").click()
        expect(self.page.locator("#hintText")).to_contain_text("H1")
        self.page.locator("#hintNext").click()
        expect(self.page.locator("#hintText")).to_contain_text("H2")
        self.page.reload()
        expect(self.page.locator("#hintNext")).to_have_attribute("data-depth", "2")
        self.visit("/assessment?lang=en")
        self.page.locator("section").filter(has=self.page.get_by_role("heading", name="Mathematics", exact=True)).get_by_role("button").click()
        expect(self.page.locator("#reserveForm")).to_be_visible()
        expect(self.page.locator("#reserveResult")).to_have_count(0)
        self.page.locator("#reserveForm input[name=answer]").fill("31/45")
        self.page.locator("#reserveForm button").click()
        expect(self.page.locator("#reserveResult")).to_contain_text("Correct")
        self.visit("/?lang=en")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        expect(self.page.locator("#missionCount")).to_have_text("0/10")
