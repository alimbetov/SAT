"""Browser qualification of the static learning simulator.
Run against an HTTP-served repository or the simulator Docker image.
Never uses real student data.
"""
import os
import json
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("SAT_BASE_URL", "http://127.0.0.1:8080").rstrip("/") + "/simulator/"

class SimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda err: self.errors.append(str(err)))
        self.page.goto(BASE)
        expect(self.page.locator("#profiles .profile")).to_have_count(50)

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [])

    def select_hero(self, name):
        self.page.locator("#profiles .profile").filter(has_text=name).first.click()
        expect(self.page.locator("#questionPanel")).to_be_visible()

    def answer_math(self, value):
        self.page.locator("#mathInput").fill(value)
        self.page.locator("#check").click()
        expect(self.page.locator("#feedback")).to_be_visible()

    def change_bank(self, bank, prefix):
        self.page.locator("#bank").select_option(bank)
        expect(self.page.locator("#meta")).to_contain_text(prefix)

    def test_external_sat_resources_localized(self):
        self.select_hero("Iron Man")
        for lang, title in [("ru", "Дополнительные ресурсы SAT"), ("kk", "Қосымша SAT ресурстары"), ("en", "Additional SAT resources")]:
            self.page.locator("#lang").select_option(lang)
            expect(self.page.locator("#satResourcesTitle")).to_have_text(title)
            for selector, href in [("#khanAcademyLink", "https://www.khanacademy.org/test-prep"), ("#bluebookLink", "https://satsuite.collegeboard.org/practice/bluebook")]:
                link = self.page.locator(selector)
                expect(link).to_be_visible()
                expect(link).to_have_attribute("href", href)
                expect(link).to_have_attribute("target", "_blank")
                expect(link).to_have_attribute("rel", "noopener noreferrer")

    def test_profile_choice_permutation_pilot(self):
        self.select_hero("Iron Man")
        self.change_bank("de", "D1-EN-A1-02-Q1")
        self.page.evaluate("state().positions.de=35;save();render()")
        expect(self.page.locator("#meta")).to_contain_text("D1-EN-A2-05-Q1")
        order=self.page.locator("#options button").evaluate_all("(els)=>els.map(e=>e.dataset.answerValue)")
        self.assertEqual(set(order), {"may","must","might","can"})
        self.page.locator("#lang").select_option("kk")
        self.assertEqual(order,self.page.locator("#options button").evaluate_all("(els)=>els.map(e=>e.dataset.answerValue)"))
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#meta")).to_contain_text("D1-EN-A2-05-Q1")
        self.assertEqual(order,self.page.locator("#options button").evaluate_all("(els)=>els.map(e=>e.dataset.answerValue)"))
        self.page.locator('#options button[data-answer-value="must"]').click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator('#options button[data-answer-value="must"]')).to_have_class("answer correct-choice")
        result=self.page.evaluate("() => ({answer:state().answers[current().id].answer,correct:state().answers[current().id].correct})")
        self.assertEqual(result,{"answer":"must","correct":True})
        self.assertGreater(self.page.evaluate("new Set(Array.from({length:20},(_,i)=>choiceOrder(current(),'profile-'+i).join(','))).size"),1)

    def test_equation_lab_guided_steps(self):
        self.select_hero("Iron Man")
        self.page.locator("#equationLabToggle").click()
        lab=self.page.locator("#equationLab")
        expect(lab.locator("ol li")).to_have_count(0)
        for _ in range(4): lab.locator("button").first.click()
        expect(lab.locator("ol")).to_contain_text("x = 5")
        expect(lab.locator("ol")).to_contain_text("22 = 22")

    def test_learning_evidence_excludes_legacy_help_and_retries(self):
        self.select_hero("Iron Man")
        data = self.page.evaluate("""() => {
            const qs=['A','B','C','D'].map(id=>({id,skill:'fractions'}));
            const st={history:[{id:'A',first:true,correct:true},
              {id:'B',first:true,correct:true,assistance:2},
              {id:'C',first:true,correct:false,assistance:0},
              {id:'C',first:false,correct:true,assistance:0},
              {id:'D',first:true,correct:true,assistance:0}],answers:{}};
            return learningEvidence(qs,st,'fractions');
        }""")
        self.assertEqual(data, {"attempted":4,"independent":2,"correct":1,"assisted":1,"unknown":1})

    def test_guided_solution_records_h4_and_excludes_independent_evidence(self):
        self.select_hero("Iron Man")
        expect(self.page.locator("#guidedPanel")).to_be_hidden()
        self.page.locator("#guidedOpen").click()
        expect(self.page.locator("#guidedPanel")).to_contain_text("7/8")
        expect(self.page.locator("#feedback")).to_be_hidden()
        self.page.reload()
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        self.assertEqual(self.page.evaluate("state().history[0].assistance"),4)
        self.assertEqual(self.page.evaluate("learningEvidence(bankData,state(),'fractions').independent"),0)

    def test_adaptive_difficulty_requires_evidence_and_comparable_scale(self):
        self.select_hero("Iron Man")
        data = self.page.evaluate("""() => {
            const qs=[{id:'A',skill:'x',difficulty:'L2'},{id:'B',skill:'x',difficulty:'L1'},
              {id:'C',skill:'x',difficulty:'L2'},{id:'D',skill:'x',difficulty:'L1'},
              {id:'E',skill:'x',difficulty:'L3'},{id:'F',skill:'x',difficulty:'Hard'},
              {id:'G',skill:'x',difficulty:'L2'}];
            const st={answers:{A:{correct:true},B:{correct:true},C:{correct:true}},
              history:['A','B','C'].map(id=>({id,first:true,correct:true,assistance:0}))};
            const good=adaptiveTarget(qs,st,'A');
            st.history.forEach(e=>e.assistance=2);
            const unknown=adaptiveTarget(qs,st,'A');
            st.history.forEach(e=>{e.assistance=0;e.correct=false;});
            const low=adaptiveTarget(qs,st,'A');
            return [good,unknown,low];
        }""")
        self.assertEqual(data,[{"index":4,"kind":"related","retry":False,"adaptive":True},
                               {"index":3,"kind":"related","retry":False},
                               {"index":3,"kind":"related","retry":False,"adaptive":True}])

    def test_review_intervals_and_early_retry_do_not_extend(self):
        self.select_hero("Iron Man")
        data = self.page.evaluate("""() => {
            const qs=[{id:'A'}], day=86400000, start=Date.parse('2026-01-01T00:00:00Z');
            const st={answers:{A:{correct:true}},history:[]};
            const add=(d,correct=true,assistance=0)=>st.history.push({id:'A',at:new Date(start+d*day).toISOString(),correct,assistance});
            add(0);add(.5);const early=reviewPlan(qs,st,start+day)[0];
            add(1);const second=reviewPlan(qs,st,start+day)[0];
            add(4);const third=reviewPlan(qs,st,start+4*day)[0];
            add(5,false);const reset=reviewPlan(qs,st,start+5*day)[0];
            return [early.interval,(early.due-start)/day,second.interval,third.interval,reset.interval];
        }""")
        self.assertEqual(data,[1,1,3,7,1])

    def test_age_mode_persists_without_restricting_bank(self):
        self.select_hero("Iron Man")
        self.page.locator("#coachLearning summary").click()
        self.page.locator("#coachAge").select_option("junior")
        self.page.locator("#coachHint").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("Нарисуй схему")
        self.page.locator("#coachAge").select_option("senior")
        self.page.locator("#coachHint").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("ограничения")
        self.page.reload()
        self.select_hero("Iron Man")
        self.page.locator("#coachLearning summary").click()
        expect(self.page.locator("#coachAge")).to_have_value("senior")
        self.change_bank("cs","CS-001")
        expect(self.page.locator("#coachAge")).to_have_value("senior")

    def test_tutor_staged_hints_persist_and_record_assistance(self):
        self.select_hero("Iron Man")
        self.page.locator("#coachHint").click()
        expect(self.page.locator("#coachStage")).to_have_text("Шаг 1/3")
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachStage")).to_have_text("Шаг 2/3")
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachMore")).to_be_hidden()
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#coachDetails")).to_be_hidden()
        self.answer_math("7/8")
        self.assertEqual(self.page.evaluate("state().history[0].assistance"), 3)
        expect(self.page.locator("#xpValue")).to_have_text("10 XP")
        expect(self.page.locator("#coachError")).to_be_hidden()

    def test_tutor_error_rationale_and_unknown_response(self):
        self.select_hero("Iron Man")
        self.answer_math("0")
        expect(self.page.locator("#coachErrorText")).to_contain_text("нельзя определить точную причину")
        self.page.locator("#selfCorrect").click()
        expect(self.page.locator("#coachErrorText")).to_contain_text("не подтверждена")
        self.change_bank("ef", "R13-EF-001")
        self.page.locator("#options button").first.click()
        self.page.locator("#check").click()
        expect(self.page.locator("#coachError")).to_be_visible()
        self.assertEqual(self.page.evaluate("tutorError(current(),state().answers[current().id],state().lang).kind"), "authored_choice")

    def test_coach_hint_retry_and_no_xp_side_effect(self):
        self.select_hero("Iron Man")
        expect(self.page.locator("#coachDetails")).to_be_hidden()
        self.page.locator("#coachHint").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("Что известно")
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("шоколадку")
        expect(self.page.locator("#coachHint")).to_have_attribute("aria-expanded", "true")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        expect(self.page.locator("#missionCount")).to_have_text("0/5")
        expect(self.page.locator("#feedback")).to_be_hidden()
        self.page.locator("#coachHint").click()
        expect(self.page.locator("#coachDetails")).to_be_hidden()
        self.answer_math("0")
        expect(self.page.locator("#coachMessage")).to_contain_text("не совпал")
        self.page.locator("#coachReview").click()
        expect(self.page.locator("#result")).to_be_focused()
        self.page.locator("#coachRecommend").click()
        expect(self.page.locator("#feedback")).to_be_hidden()
        expect(self.page.locator("#coachMessage")).to_contain_text("ещё раз")
        self.answer_math("7/8")
        expect(self.page.locator("#xpValue")).to_have_text("5 XP")
        expect(self.page.locator("#firstStats")).to_contain_text("0/1")
        self.page.locator("#coachRecommend").click()
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-002")
        expect(self.page.locator("#coachDetails")).to_be_hidden()

    def test_coach_fallback_localization_and_profile_isolation(self):
        self.select_hero("Iron Man")
        self.change_bank("sm", "R13-SM-001")
        # Synthetic missing-EXTRA fixture in this isolated page only.
        # Do not depend on an uncovered production question: coverage can reach 100%.
        self.assertTrue(self.page.evaluate("Boolean(current().pedagogy?.hint?.en)"))
        self.page.evaluate("delete current().pedagogy;render()")
        self.assertFalse(self.page.evaluate("Boolean(current().pedagogy)"))
        self.page.locator("#lang").select_option("kk")
        self.page.locator("#coachHint").click()
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("авторлық EXTRA")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#coachDetails")).to_be_hidden()
        self.page.locator("#coachHint").click()
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("no authored EXTRA hint")
        expect(self.page.locator("#feedback")).to_be_hidden()
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#coachDetails")).to_be_hidden()
        expect(self.page.locator("#coachTitle")).to_contain_text("Учебный помощник")
        expect(self.page.locator("#coachRecommend")).to_be_hidden()

    def test_algebra_authored_hint_localization(self):
        self.select_hero("Iron Man")
        self.change_bank("da", "PV2-DR-ALG-linear_equations-1-01")
        self.page.locator("#lang").select_option("kk")
        self.page.locator("#coachHint").click()
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("Теңдік белгісінің екі жағындағы")
        expect(self.page.locator("#feedback")).to_be_hidden()
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#coachDetails")).to_be_hidden()
        self.page.locator("#coachHint").click()
        self.page.locator("#coachMore").click()
        expect(self.page.locator("#coachDetails")).to_contain_text("Look for terms containing x")
        expect(self.page.locator("#feedback")).to_be_hidden()

    def test_coach_recommendation_prioritizes_unresolved_same_skill(self):
        self.select_hero("Iron Man")
        result = self.page.evaluate("""() => {
            const questions = [{id:'A',skill:'fractions'},{id:'B',skill:'fractions'},
              {id:'C',skill:'fractions'},{id:'D',skill:'algebra'}];
            const st={answers:{A:{correct:true},B:{correct:false},D:{correct:false}}};
            const first=coachTarget(questions,st,'A');
            st.answers.B.self=true;
            const second=coachTarget(questions,st,'A');
            st.answers.C={correct:true};
            const third=coachTarget(questions,st,'A');
            st.answers.D.correct=true;
            return [first,second,third,coachTarget(questions,st,'A')];
        }""")
        self.assertEqual(result, [{"index":1,"kind":"weak","retry":True},
                                  {"index":2,"kind":"related","retry":False},
                                  {"index":3,"kind":"weak","retry":True}, None])

    def test_school_ui_mission_xp_recovery_and_isolation(self):
        self.select_hero("Iron Man")
        expect(self.page.locator("#missionCount")).to_have_text("0/5")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        self.page.locator("#missionGoal").select_option("10")
        self.answer_math("0")
        expect(self.page.locator("#missionCount")).to_have_text("1/10")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        self.page.locator("#selfCorrect").click()
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        self.page.locator("#retry").click()
        self.answer_math("7/8")
        expect(self.page.locator("#xpValue")).to_have_text("5 XP")
        expect(self.page.locator("#achievementList .earned")).to_have_count(2)
        self.page.locator("#retry").click()
        self.answer_math("7/8")
        expect(self.page.locator("#missionCount")).to_have_text("1/10")
        expect(self.page.locator("#xpValue")).to_have_text("5 XP")
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#missionCount")).to_have_text("0/5")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#missionCount")).to_have_text("1/10")
        expect(self.page.locator("#xpValue")).to_have_text("5 XP")
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.page.locator("#reset").click()
        expect(self.page.locator("#missionCount")).to_have_text("0/10")
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")

    def test_school_ui_subject_navigation_and_first_answer_xp(self):
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        expect(self.page.locator("#xpValue")).to_have_text("10 XP")
        self.page.locator("#trackCS").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-001")
        expect(self.page.locator("#trackCS")).to_have_attribute("aria-pressed", "true")
        self.answer_math("24")
        expect(self.page.locator("#xpValue")).to_have_text("20 XP")
        self.page.locator("#trackEnglish").click()
        expect(self.page.locator("#meta")).to_contain_text("R13-EF-001")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#missionTitle")).to_have_text("Бүгінгі тапсырмалар")
        expect(self.page.locator("#trackEnglish")).to_have_text("Ағылшын")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#missionTitle")).to_have_text("Today's questions")
        expect(self.page.locator("#check")).to_have_text("Check")
        self.page.locator("#options button").filter(has_text="B. an").click()
        self.page.locator("#check").click()
        expect(self.page.locator("#options .correct-choice")).to_have_count(1)
        expect(self.page.locator("#options .correct-choice")).to_contain_text("Correct choice")
        expect(self.page.locator("#xpValue")).to_have_text("30 XP")

    def test_school_ui_mobile_question_first_no_horizontal_overflow(self):
        self.page.set_viewport_size({"width": 375, "height": 812})
        self.select_hero("Iron Man")
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
        self.assertLess(self.page.locator("#questionPanel").bounding_box()["y"], self.page.locator("#studySidebar").bounding_box()["y"])
        self.answer_math("7/8")
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
        expect(self.page.locator("#extraLesson")).to_be_visible()

    def test_all_50_profiles_can_enter(self):
        for i in range(50):
            self.page.locator("#profiles .profile").nth(i).click()
            expect(self.page.locator("#questionPanel")).to_be_visible()
            expect(self.page.locator("#firstStats")).to_contain_text("0/0")
            self.page.locator("#logout").click()
            expect(self.page.locator("#login")).to_be_visible()

    def test_filters_and_search(self):
        self.page.locator("#profileGroup").select_option("female")
        expect(self.page.locator("#profiles .profile")).to_have_count(25)
        self.page.locator("#profileGroup").select_option("male")
        expect(self.page.locator("#profiles .profile")).to_have_count(25)
        self.page.locator("#profileGroup").select_option("all")
        self.page.locator("#profileSearch").fill("Тони Старк")
        expect(self.page.locator("#profiles .profile")).to_have_count(1)
        expect(self.page.locator("#profiles .profile")).to_contain_text("Iron Man")

    def test_isolation_reload_and_reset(self):
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-002")
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#firstStats")).to_contain_text("0/0")
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-001")
        self.answer_math("0")
        expect(self.page.locator("#firstStats")).to_contain_text("0/1")
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-002")
        expect(self.page.locator("#firstStats")).to_contain_text("1/1")
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.page.locator("#reset").click()
        expect(self.page.locator("#firstStats")).to_contain_text("0/0")
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#firstStats")).to_contain_text("0/1")

    def test_retry_preserves_first_score_and_weak_skill(self):
        self.select_hero("Iron Man")
        self.answer_math("0")
        expect(self.page.locator("#firstStats")).to_contain_text("0/1")
        self.page.locator("#retry").click()
        self.answer_math("0.875")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#firstStats")).to_contain_text("0/1")
        expect(self.page.locator("#firstStats")).to_contain_text("2 всего попыток")
        expect(self.page.locator("#history")).to_contain_text("повторная")
        self.page.locator("#weakNext").click()
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-002")

    def test_self_review_does_not_award_first_score(self):
        self.select_hero("Iron Man")
        self.answer_math("0")
        self.page.locator("#selfCorrect").click()
        expect(self.page.locator("#result")).to_contain_text("Самопроверка")
        expect(self.page.locator("#firstStats")).to_contain_text("0/1")

    def test_four_banks_and_three_explanation_languages(self):
        self.select_hero("Iron Man")
        self.change_bank("sm", "R13-SM-001")
        self.answer_math("6")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        explanations = set()
        for lang in ("ru", "kk", "en"):
            self.page.locator("#lang").select_option(lang)
            explanations.add(self.page.locator("#explanation").inner_text())
        self.assertEqual(len(explanations), 3)
        self.change_bank("ef", "R13-EF-001")
        expect(self.page.locator("#options button")).to_have_count(4)
        self.page.locator("#options button").filter(has_text="B. an").click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.change_bank("rw", "R13-RW-001")
        expect(self.page.locator("#passage")).to_contain_text("schoolyards")
        expect(self.page.locator("#options button")).to_have_count(4)
        self.change_bank("fm", "R13-FM-001")

    def test_design_memory_cards_post_answer_and_mobile(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.select_hero("Iron Man")
        self.change_bank("ef", "R13-EF-001")
        self.page.evaluate("state().positions.ef=6;save();render()")
        expect(self.page.locator("#meta")).to_contain_text("R13-EF-007")
        expect(self.page.locator("#lessonPath [aria-current=step]")).to_contain_text("1")
        expect(self.page.locator("#memoryAnchor")).to_have_count(0)
        answer=self.page.evaluate("current().answer_en")
        self.page.locator("#options button").filter(has_text=answer).last.click()
        self.page.locator("#check").click()
        expect(self.page.locator("#feedback")).to_be_visible()
        expect(self.page.locator("#lessonPath [aria-current=step]")).to_contain_text("2")
        self.page.locator("#memoryAnchor summary").click()
        expect(self.page.locator("#memoryDiagram .ka-diagram-cell")).to_have_count(2)
        expect(self.page.locator("#memoryDiagram")).to_be_visible()
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#memoryAnchor")).not_to_have_attribute("open", "")
        self.page.locator("#recallDraft").fill("He, she and it take a different verb ending.")
        expect(self.page.locator("#recallDraft")).to_be_visible()
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 391)

    def test_design_recall_draft_save_reload_and_profile_isolation(self):
        self.select_hero("Iron Man")
        self.change_bank("ef", "R13-EF-001")
        self.page.evaluate("state().positions.ef=72;save();render()")
        self.page.locator("#lang").select_option("en")
        self.page.locator('#options button[data-answer-value="sheep"]').click()
        self.page.locator("#check").click()
        self.page.locator("#activeRecall summary").click()
        self.page.locator("#recallDraft").fill("One sheep, many sheep.")
        self.page.get_by_role("button", name="Save on this device").click()
        expect(self.page.locator("#activeRecall [role=status]")).to_have_text("Draft saved on this device.")
        self.page.reload()
        self.select_hero("Iron Man")
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#recallDraft")).to_have_value("One sheep, many sheep.")
        self.page.get_by_role("button", name="Delete draft").click()
        expect(self.page.locator("#recallDraft")).to_have_value("")
        self.page.locator("#lang").select_option("kk")
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#recallDraft")).to_have_value("")

    def test_design_progressive_steps_and_memory_cleanup(self):
        self.page.set_viewport_size({"width": 320, "height": 760})
        self.select_hero("Iron Man")
        self.change_bank("ef", "R13-EF-001")
        self.page.evaluate("state().positions.ef=95;save();render()")
        expect(self.page.locator("#meta")).to_contain_text("R13-EF-096")
        expect(self.page.locator("#memoryAnchor")).to_have_count(0)
        self.page.locator('#options button[data-answer-value="few"]').click()
        self.page.locator("#check").click()
        expect(self.page.locator("#extraSteps > li:visible")).to_have_count(1)
        self.page.locator("#lessonNext").click()
        expect(self.page.locator("#extraSteps > li:visible")).to_have_count(2)
        self.page.locator("#lessonAll").click()
        expect(self.page.locator("#extraSteps > li:visible")).to_have_count(3)
        self.page.locator("#memoryAnchor summary").focus()
        self.page.keyboard.press("Enter")
        expect(self.page.locator("#memoryDiagram .ka-diagram-cell")).to_have_count(2)
        self.page.locator("#activeRecall summary").click()
        expect(self.page.locator("#memoryAnchor")).not_to_have_attribute("open", "")
        overflow = self.page.evaluate("""() => {
            const root = document.documentElement, width = root.clientWidth;
            const describe = el => {
                const r = el.getBoundingClientRect(), css = getComputedStyle(el);
                return {tag: el.tagName, id: el.id, className: String(el.className),
                        left: Math.round(r.left), right: Math.round(r.right),
                        width: Math.round(r.width), clientWidth: el.clientWidth,
                        scrollWidth: el.scrollWidth, minWidth: css.minWidth,
                        whiteSpace: css.whiteSpace, overflowX: css.overflowX,
                        before: getComputedStyle(el, '::before').content,
                        after: getComputedStyle(el, '::after').content};
            };
            const boxes = [...document.querySelectorAll('body *')].filter(el => {
                const r = el.getBoundingClientRect();
                return r.width > 0 && (r.right > width + 0.5 || r.left < -0.5 ||
                    (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 1));
            }).map(describe).slice(0, 35);
            const text = [];
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            for(let n; (n = walker.nextNode()) && text.length < 20;) {
                if(!n.textContent.trim()) continue;
                const range = document.createRange(); range.selectNodeContents(n);
                for(const r of range.getClientRects()) {
                    if(r.width > 0 && (r.right > width + 0.5 || r.left < -0.5)) {
                        text.push({parent: describe(n.parentElement), text: n.textContent.trim().slice(0,100),
                            left: Math.round(r.left), right: Math.round(r.right)}); break;
                    }
                }
            }
            return {viewport: {innerWidth, clientWidth: width, scrollWidth: root.scrollWidth,
                               scrollX, visualWidth: visualViewport?.width},
                    root: describe(root), body: describe(document.body), boxes, text};
        }""")
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 320,
                             f"Mobile overflow elements: {overflow}")
        self.page.locator("#next").click()
        expect(self.page.locator("#memoryAnchor")).to_have_count(0)
        expect(self.page.locator("#extraSteps")).to_have_count(0)

    def test_extra_lesson_and_transfer_reveal(self):
        self.select_hero("Iron Man")
        expect(self.page.locator("#extraHint")).to_be_visible()
        expect(self.page.locator("#feedback")).to_be_hidden()
        self.page.locator("#extraHint summary").click()
        expect(self.page.locator("#extraHintText")).to_contain_text("шоколадку")
        self.answer_math("7/8")
        expect(self.page.locator("#extraLesson")).to_be_visible()
        expect(self.page.locator("#extraHint")).to_be_hidden()
        expect(self.page.locator("#extraBody")).to_contain_text("Пошаговое решение")
        expect(self.page.locator("#extraTransferSolution")).to_be_hidden()
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("5/6")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#extraTitle")).to_contain_text("Тереңдетілген")
        expect(self.page.locator("#extraTransferSolution")).to_be_hidden()
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#extraBody")).to_contain_text("Step-by-step solution")
        self.change_bank("ef", "R13-EF-001")
        self.page.locator("#options button").filter(has_text="B. an").click()
        self.page.locator("#check").click()
        expect(self.page.locator("#extraBody")).to_contain_text("All answer choices explained")
        expect(self.page.locator("#extraBody li")).to_have_count(7)

    def test_computer_science_and_historical_banks(self):
        self.select_hero("Iron Man")
        expect(self.page.locator("#summary")).to_contain_text("/1301")
        self.change_bank("cs", "CS-001")
        self.answer_math("24")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        for _ in range(12):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-013")
        expect(self.page.locator("#options button")).to_have_count(4)
        expect(self.page.locator("#options button").nth(1)).to_contain_text("Оперативная память")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#options button").nth(1)).to_contain_text("Жедел жад")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.change_bank("dm", "D1-")
        expect(self.page.locator("#options button")).to_have_count(4)
        self.page.locator("#options button").first.click()
        self.page.locator("#check").click()
        expect(self.page.locator("#explanation")).to_contain_text("3 көбейткішін екі қосылғышқа да таратамыз")
        self.change_bank("de", "D1-EN-")
        expect(self.page.locator("#options button")).to_have_count(4)
        self.change_bank("mm", "PV2-MIX-ALG-01")
        expect(self.page.locator("#options button")).to_have_count(4)
        self.page.locator("#options button").first.click()
        self.page.locator("#check").click()
        expect(self.page.locator("#explanation")).to_contain_text("7-ні азайтып")
        expect(self.page.locator("#explanation")).not_to_contain_text("перевод пока не готов")

    def test_r81_legacy_cs_extra_trace_and_mcq_rationales(self):
        self.select_hero("Iron Man")
        self.change_bank("cs", "CS-001")
        for _ in range(4):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-005")
        expect(self.page.locator("#extraHint")).to_be_visible()
        self.answer_math("14")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraLesson")).to_be_visible()
        trace = self.page.locator(".trace-table")
        expect(trace.locator("tbody tr")).to_have_count(1)
        for _ in range(2):
            self.page.locator(".trace-scroll + .row").get_by_role("button", name="Следующий шаг", exact=True).click()
        expect(trace.locator("tbody tr.active")).to_contain_text("14")
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("12")
        for _ in range(8):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-013")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        for lang, phrase in (("ru", "долговременного хранения"), ("kk", "ұзақ мерзімді"), ("en", "persistent storage")):
            self.page.locator("#lang").select_option(lang)
            expect(self.page.locator("#extraBody")).to_contain_text(phrase)
            expect(self.page.locator("#extraBody li")).to_have_count(7)

    def test_r83e_geometry_diagnostic_closure(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(112):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-GEO-03-Q3")
        self.page.locator("#options button").nth(2).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator(".triangle-angle")).to_be_visible()
        expect(self.page.locator("#extraBody li")).to_have_count(7)
        for _ in range(7):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-GEO-04-Q5")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("4π cm")

    def test_r83d_prediction_and_conditional_probability(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(81):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-PSD-04-Q2")
        self.page.locator("#options button").nth(2).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator(".graph-values")).to_contain_text("y=2x+3: 11")
        for _ in range(7):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-PSD-05-Q4")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#extraBody")).to_contain_text("outcomes satisfying B")
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("7/12")

    def test_r83c_algebra_diagnostic_closure(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(45):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-ALG-02-Q1")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator(".graph-values")).to_contain_text("y=9−2x: 5")
        for _ in range(16):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-ALG-05-Q2")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("x<−4")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#extraBody")).to_contain_text("negative number reverses")

    def test_r83b2_nonlinear_intersection_graph(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(44):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-ADV-09-Q5")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator(".graph-values")).to_contain_text("y=x²: 9")
        expect(self.page.locator(".graph-values")).to_contain_text("y=2x+3: 9")
        self.page.locator(".graph-x").evaluate("(e) => { e.value = '-1'; e.dispatchEvent(new Event('input')); }")
        expect(self.page.locator(".graph-values")).to_contain_text("y=x²: 1")
        expect(self.page.locator(".graph-values")).to_contain_text("y=2x+3: 1")
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("x=−1,4")

    def test_r83b1_rational_domain_lesson(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(21):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-ADV-05-Q2")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraBody li")).to_have_count(7)
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("x≠5")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#extraBody")).to_contain_text("бастапқы шектеулерді")

    def test_r83a_diagnostic_expansion_and_quadratic_graph(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        expect(self.page.locator("#extraHint")).to_be_visible()
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraBody li")).to_have_count(7)
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("10x−15")
        for _ in range(5):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-ADV-02-Q1")
        self.page.locator("#options button").nth(2).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator(".graph-values")).to_contain_text("y=x²: 9")
        self.page.locator(".graph-x").evaluate("(e) => { e.value = '-3'; e.dispatchEvent(new Event('input')); }")
        expect(self.page.locator(".graph-values")).to_contain_text("y=x²: 9")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#extraBody")).to_contain_text("екі нақты шешімі")

    def test_r82_informatics_expansion(self):
        self.select_hero("Iron Man")
        self.change_bank("cs", "CS-001")
        expect(self.page.locator("#stats")).to_contain_text("/100")
        for _ in range(60):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-061")
        self.answer_math("12")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraLesson")).to_be_visible()
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("17")
        for _ in range(39):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-100")
        self.page.locator("#lang").select_option("en")
        self.page.locator("#options button").first.click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraBody")).to_contain_text("rare-class recall")
        expect(self.page.locator("#extraBody li")).to_have_count(7)

    def test_all_historical_banks_and_cs_extra(self):
        self.select_hero("Iron Man")
        for bank, prefix, count in [
            ("da", "PV2-DR-ALG-", 100),
            ("dv", "PV2-DR-ADV-", 180),
            ("dp", "PV2-DR-PSD-", 140),
            ("dg", "PV2-DR-GEO-", 80),
            ("tm", "PV2-TIMED-", 44),
            ("pi", "D1-", 25),
        ]:
            self.change_bank(bank, prefix)
            expect(self.page.locator("#questionPanel")).to_be_visible()
            expect(self.page.locator("#stats")).to_contain_text("/" + str(count))
        self.page.locator("#lang").select_option("ru")
        self.page.locator("#options button").first.click()
        self.page.locator("#check").click()
        expect(self.page.locator("#explanation")).not_to_be_empty()
        self.change_bank("cs", "CS-001")
        for _ in range(24):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-025")
        expect(self.page.locator("#extraHint")).to_be_visible()
        self.answer_math("1000")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraLesson")).to_be_visible()
        expect(self.page.locator("#extraBody")).to_contain_text("Контрольное упражнение")

    def test_cs_case_sensitive_output_and_localized_pilot(self):
        self.select_hero("Iron Man")
        self.change_bank("cs", "CS-001")
        for _ in range(39):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-040")
        self.answer_math("lma")
        expect(self.page.locator("#result")).not_to_have_text("Правильно")
        self.page.locator("#retry").click()
        self.answer_math("LMA")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.change_bank("pi", "D1-ALG-01-Q1")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#stem")).to_contain_text("теңдеуін")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#extraLesson")).to_be_visible()
        expect(self.page.locator("#extraBody")).to_contain_text("Қадамдық шешім")

    def test_interactive_code_trace(self):
        self.select_hero("Iron Man")
        self.change_bank("cs", "CS-001")
        for _ in range(45):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-046")
        self.answer_math("16")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        trace = self.page.locator(".trace-table")
        expect(trace.locator("tbody tr")).to_have_count(1)
        for _ in range(4):
            self.page.locator(".trace-scroll + .row").get_by_role("button", name="Следующий шаг", exact=True).click()
        expect(trace.locator("tbody tr")).to_have_count(5)
        expect(trace.locator("tbody tr.active")).to_contain_text("False")
        expect(self.page.locator(".trace-scroll + .row").get_by_role("button", name="Следующий шаг", exact=True)).to_be_disabled()
        self.page.locator(".trace-scroll + .row").get_by_role("button", name="Сначала", exact=True).click()
        expect(trace.locator("tbody tr")).to_have_count(1)
        self.page.locator("#lang").select_option("en")
        expect(trace.locator("thead")).to_contain_text("x before check")

    def test_interactive_quadratic_graph(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(43):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-ADV-09-Q4")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator(".graph-values")).to_contain_text("x = 1")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 2x − 1: 1")
        self.page.locator(".graph-x").evaluate("(e) => { e.value = '2'; e.dispatchEvent(new Event('input')); }")
        expect(self.page.locator(".graph-values")).to_contain_text("y = x²: 4")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 2x − 1: 3")

    def test_diagnostic_localization_closure_and_parallel_graph(self):
        self.select_hero("Iron Man")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(119):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-GEO-04-Q5")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#stem")).to_contain_text("доғасының ұзындығын")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#explanation")).to_contain_text("шеңбердің")
        self.change_bank("pi", "D1-ALG-01-Q1")
        for _ in range(3):
            self.page.locator("#next").click()
        self.page.locator("#options button").nth(3).click()
        self.page.locator("#check").click()
        expect(self.page.locator(".graph-values")).to_contain_text("y = 2x + 6: 6")
        self.page.locator(".graph-x").evaluate("(e) => { e.value = '2'; e.dispatchEvent(new Event('input')); }")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 2x + 6: 10")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 2x + 7: 11")

    def test_sine_triangle_and_algebra_localization(self):
        self.select_hero("Iron Man")
        self.change_bank("da", "PV2-DR-ALG-linear_equations-1-01")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#stem")).to_contain_text("айнымалы екі жақта")
        self.change_bank("dm", "D1-ADV-01-Q1")
        for _ in range(111):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("D1-GEO-03-Q2")
        self.page.locator("#options button").first.click()
        self.page.locator("#check").click()
        expect(self.page.locator(".triangle-values")).to_contain_text("sin θ = 0.6")
        self.page.locator(".triangle-angle").evaluate("(e) => { e.value = '30'; e.dispatchEvent(new Event('input')); }")
        expect(self.page.locator(".triangle-values")).to_contain_text("sin θ = 0.5")

    def test_absolute_value_extra_transfer(self):
        self.select_hero("Iron Man")
        self.change_bank("dv", "PV2-DR-ADV-absolute_value-1-01")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#extraHint")).to_be_visible()
        self.answer_math("8")
        expect(self.page.locator("#extraLesson")).to_be_visible()
        expect(self.page.locator("#extraBody")).to_contain_text("distance from zero")
        self.page.locator("#extraTransferLabel").click()
        expect(self.page.locator("#extraTransferSolution")).to_contain_text("13+4=17")

    def test_advanced_localization_and_foundation_graph(self):
        self.select_hero("Iron Man")
        self.change_bank("dv", "PV2-DR-ADV-absolute_value-1-01")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#stem")).to_contain_text("мәнін табыңыз")
        self.answer_math("8")
        expect(self.page.locator("#explanation")).to_contain_text("нөлге дейінгі қашықтық")
        self.change_bank("fm", "R13-FM-001")
        for _ in range(24):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-025")
        self.answer_math("6")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 7x + 2: 44")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 4x + 20: 44")
        self.page.locator(".graph-x").evaluate("(e) => { e.value = '5'; e.dispatchEvent(new Event('input')); }")
        expect(self.page.locator(".graph-values")).to_contain_text("y = 7x + 2: 37")

    def test_data_analysis_localization_and_binary_trace(self):
        self.select_hero("Iron Man")
        self.change_bank("dp", "PV2-DR-PSD-observational_studies_experiments-1-01")
        self.page.locator("#lang").select_option("ru")
        expect(self.page.locator("#stem")).to_contain_text("Исследователи регистрируют сон")
        expect(self.page.locator("#options button").nth(1)).to_contain_text("Наблюдательное исследование")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#explanation")).to_contain_text("бақылаулық зерттеу")
        self.page.locator("#lang").select_option("ru")
        self.change_bank("cs", "CS-001")
        self.page.locator("#next").click()
        self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("CS-003")
        self.answer_math("11")
        trace = self.page.locator(".trace-table")
        expect(trace.locator("tbody tr")).to_have_count(1)
        for _ in range(3):
            self.page.locator(".trace-scroll + .row").get_by_role("button", name="Следующий шаг", exact=True).click()
        expect(trace.locator("tbody tr")).to_have_count(4)
        expect(trace.locator("tbody tr.active")).to_contain_text("11")

    def test_geometry_localization_and_probability_context(self):
        self.select_hero("Iron Man")
        self.change_bank("dg", "PV2-DR-GEO-area_volume-1-01")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#stem")).to_contain_text("см²")
        expect(self.page.locator("#options button").nth(1)).to_contain_text("Аудан")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.change_bank("dp", "PV2-DR-PSD-observational_studies_experiments-1-01")
        for _ in range(70):
            self.page.locator("#next").click()
        expect(self.page.locator("#meta")).to_contain_text("PV2-DR-PSD-probability_conditional_probability-2-01")
        expect(self.page.locator("#stem")).to_contain_text("Барлығы 40 оқушы")
        self.page.locator("#lang").select_option("ru")
        expect(self.page.locator("#stem")).to_contain_text("Всего 40 учеников")
        self.answer_math("0.5")
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#stem")).to_contain_text("40 students total")

    def test_mixed_and_timed_localization(self):
        self.select_hero("Iron Man")
        self.change_bank("mm", "PV2-MIX-ALG-01")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#stem")).to_contain_text("қанағаттандырады")
        self.page.locator("#options button").nth(2).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        expect(self.page.locator("#explanation")).to_contain_text("x=6")
        self.change_bank("tm", "PV2-TIMED-1-01")
        self.page.locator("#lang").select_option("ru")
        expect(self.page.locator("#stem")).to_contain_text("удовлетворяет")
        self.page.locator("#options button").nth(1).click()
        self.page.locator("#check").click()
        expect(self.page.locator("#result")).to_have_text("Правильно")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#explanation")).to_contain_text("divide by 7")

    def test_mobile_layout(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.select_hero("Iron Man")
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.answer_math("7/8")
        expect(self.page.locator("#result")).to_have_text("Правильно")

    def test_bank_fetch_failure_is_visible(self):
        self.page.route("**/r13_1_math_foundation.json", lambda route: route.fulfill(status=503, body="unavailable"))
        self.page.locator("#profiles .profile").filter(has_text="Iron Man").first.click()
        expect(self.page.locator("#loadStatus")).to_contain_text("HTTP 503")
        expect(self.page.locator("#questionPanel")).to_be_hidden()
        self.change_bank("ef", "R13-EF-001")
        expect(self.page.locator("#questionPanel")).to_be_visible()

    def test_family_full_bank_inventory_and_trilingual_pedagogy(self):
        expect(self.page.locator("#familyInventory")).to_contain_text("1301")
        result = self.page.evaluate("""async () => {
            const ids = new Set(), totals = {questions:0, explanations:0, lessons:0, hints:0, transfers:0, memory:0};
            const tri = x => ["kk","ru","en"].every(l => typeof x?.[l] === "string" && x[l].trim());
            for(const [title,file,count] of Object.values(sources)){
                const response = await fetch("../practice/question_bank/"+file,{cache:"no-store"});
                if(!response.ok) throw Error(file+" "+response.status);
                const {questions} = await response.json();
                if(questions.length!==count) throw Error(file+" count");
                for(const q of questions){
                    if(!q.id||ids.has(q.id))throw Error("Duplicate "+q.id);
                    ids.add(q.id); totals.questions++;
                    const p=q.pedagogy||{};
                    if(tri(q.explanation))totals.explanations++;
                    if(tri(p.concept)&&p.steps?.length&&p.steps.every(tri))totals.lessons++;
                    if(p.progressive_hints?.length===3&&p.progressive_hints.every(tri))totals.hints++;
                    if(tri(p.transfer?.prompt)&&tri(p.transfer?.solution)&&String(p.transfer?.answer??"").trim())totals.transfers++;
                    if(tri(p.mnemonic)&&tri(p.recall_prompt))totals.memory++;
                }
            }
            return totals;
        }""")
        self.assertEqual(result["questions"],1301)
        for field in ("explanations","lessons","hints","transfers"):
            self.assertEqual(result[field],result["questions"],field)
        self.assertGreaterEqual(result["memory"],452)

    def test_family_routes_are_optional_localized_and_profile_scoped(self):
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        self.page.locator("#familyRouteSelect").select_option("grade6")
        expect(self.page.locator("#familyRouteBanks button")).to_have_count(6)
        expect(self.page.locator("#coachAge")).to_have_value("junior")
        self.page.locator('#familyRouteBanks button[data-bank="cs"]').click()
        expect(self.page.locator("#meta")).to_contain_text("CS-001")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#familyRouteTitle")).to_have_text("Оқу бағыты")
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#familyRouteSelect")).to_have_value("grade6")
        expect(self.page.locator("#bank")).to_have_value("cs")
        self.assertEqual(self.page.evaluate("state().answers['R13-FM-001'].correct"),True)
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#familyRouteSelect")).to_have_value("free")
        self.page.locator("#familyRouteSelect").select_option("grade9")
        expect(self.page.locator("#familyRouteBanks button")).to_have_count(9)
        expect(self.page.locator("#coachAge")).to_have_value("senior")
        self.page.locator('#familyRouteBanks button[data-bank="rw"]').click()
        expect(self.page.locator("#meta")).to_contain_text("R13-RW-001")
        self.page.locator("#bank").select_option("ef")
        expect(self.page.locator("#meta")).to_contain_text("R13-EF-001")
        self.page.set_viewport_size({"width": 360, "height": 800})
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))

    def test_hero_dashboard_catalog_groups_and_navigation(self):
        self.select_hero("Iron Man")
        expect(self.page.locator("#heroSubjects button")).to_have_count(5)
        counts = self.page.locator("#heroSubjects .hero-subject-count").all_text_contents()
        self.assertEqual([int(x.split()[0]) for x in counts], [784,180,212,100,25])
        self.assertEqual(sum(int(x.split()[0]) for x in counts),1301)
        self.assertEqual(self.page.evaluate("new Set(heroGroups.flatMap(g=>g.banks)).size"),14)
        expect(self.page.locator("#heroHomeProgress")).to_have_text("0/1301 выполнено")
        self.page.locator("#heroContinue").click()
        expect(self.page.locator("#questionPanel")).to_be_focused()
        self.page.locator("#heroReview").click()
        expect(self.page.locator("#coachLearning")).to_have_attribute("open","")
        expect(self.page.locator("#coachLearning")).to_be_focused()
        self.page.locator("#heroProgress").click()
        expect(self.page.locator("#studySidebar")).to_be_focused()
        self.assertEqual(self.page.evaluate("state().history.length"),0)
        self.page.locator('#heroSubjects button[data-subject="sat"]').click()
        expect(self.page.locator("#meta")).to_contain_text("R13-SM-001")
        expect(self.page.locator('#heroSubjects button[data-subject="sat"]')).to_have_attribute("aria-pressed","true")
        self.page.locator("#bank").select_option("rw")
        expect(self.page.locator("#meta")).to_contain_text("R13-RW-001")
        expect(self.page.locator('#heroSubjects button[data-subject="sat"]')).to_have_attribute("aria-pressed","true")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#heroHomeTitle")).to_have_text("Менің академиям")
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#heroHomeTitle")).to_have_text("My academy")

    def test_hero_cards_show_real_progress_and_preserve_mobile_layout(self):
        self.page.set_viewport_size({"width":320,"height":780})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        expect(self.page.locator("#heroHomeProgress")).to_have_text("1/1301 выполнено")
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.page.locator("#logout").click()
        hero=self.page.locator("#profiles .profile").filter(has_text="Iron Man").first
        expect(hero.locator(".profile-level")).to_have_text("Уровень 1 · 10 XP")
        expect(hero.locator(".profile-progress")).to_have_attribute("value","1")
        other=self.page.locator("#profiles .profile").filter(has_text="Black Widow").first
        expect(other.locator(".profile-level")).to_have_text("Уровень 1 · 0 XP")
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#heroHomeProgress")).to_have_text("1/1301 выполнено")

    def test_knowledge_map_conserves_inventory_and_tracks_real_evidence(self):
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        self.page.locator("#heroGalaxyOpen").click()
        expect(self.page.locator("#galaxyStatus")).to_have_text("Проверено ID: 1301",timeout=15000)
        expect(self.page.locator("#galaxyBank")).to_have_value("fm")
        row=self.page.locator('.galaxy-skill[data-bank="fm"][data-skill="fractions"]')
        expect(row.locator(".galaxy-attempted")).to_contain_text("1/")
        expect(row.locator(".galaxy-evidence")).to_contain_text("1/1")
        self.page.locator("#galaxyBank").select_option("all")
        expect(self.page.locator("#galaxySummary")).to_contain_text("1301 заданий")
        self.page.locator("#galaxyBank").select_option("cs")
        target=self.page.locator('#galaxyRows button').first
        qid=target.get_attribute("data-question")
        target.click()
        expect(self.page.locator("#meta")).to_contain_text(qid)
        self.assertEqual(self.page.evaluate("state().history.length"),1)
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#galaxyTitle")).to_have_text("Білім картасы")
        self.page.set_viewport_size({"width":320,"height":800})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#heroGalaxy")).to_be_hidden()
        self.page.locator("#heroGalaxyOpen").click()
        row=self.page.locator('.galaxy-skill[data-bank="fm"][data-skill="fractions"]')
        expect(row.locator(".galaxy-attempted")).to_contain_text("0/")
        self.assertEqual(self.page.evaluate("state().history.length"),0)

    def test_knowledge_map_failure_is_visible_and_recoverable(self):
        self.select_hero("Iron Man")
        pattern="**/r13_4_sat_reading_writing.json"
        self.page.route(pattern,lambda route: route.fulfill(status=503,body="unavailable"))
        self.page.locator("#heroGalaxyOpen").click()
        expect(self.page.locator("#galaxyRetry")).to_be_visible(timeout=15000)
        expect(self.page.locator("#galaxyRows .galaxy-skill")).to_have_count(0)
        expect(self.page.locator("#questionPanel")).to_be_visible()
        self.page.unroute(pattern)
        self.page.locator("#galaxyRetry").click()
        expect(self.page.locator("#galaxyStatus")).to_have_text("Проверено ID: 1301",timeout=15000)
        self.page.locator("#galaxySearch").fill("not-a-real-skill")
        expect(self.page.locator("#galaxyRows")).to_have_text("Нет совпадений")
        self.assertEqual(self.page.evaluate("state().history.length"),0)

    def test_memory_library_catalog_and_post_attempt_visibility(self):
        self.select_hero("Iron Man")
        self.page.locator("#heroMemoryOpen").click()
        expect(self.page.locator("#librarySummary")).to_have_text("452 материалов",timeout=15000)
        self.page.locator("#libraryBank").select_option("fm")
        expect(self.page.locator("#librarySummary")).to_have_text("40 материалов")
        card=self.page.locator('.library-card[data-question="R13-FM-001"]')
        expect(card.locator("button")).to_have_text("Решить задание")
        card.locator("button").click()
        expect(self.page.locator("#meta")).to_contain_text("R13-FM-001")
        expect(self.page.locator("#libraryPreview")).to_be_hidden()
        self.answer_math("7/8")
        expect(card.locator("button")).to_have_text("Открыть")
        card.locator("button").click()
        expect(self.page.locator("#libraryPreview")).to_be_visible()
        expect(self.page.locator("#libraryPreview details")).not_to_have_attribute("open","")
        self.assertEqual(self.page.evaluate("state().history.length"),1)
        self.page.locator("#libraryMode").select_option("upcoming")
        expect(self.page.locator("#librarySummary")).to_have_text("1 материалов")
        self.page.evaluate("state().history[0].at=new Date(Date.now()-2*86400000).toISOString();save()")
        self.page.locator("#libraryMode").select_option("due")
        expect(self.page.locator("#librarySummary")).to_have_text("1 материалов")
        self.page.locator('.library-card[data-question="R13-FM-001"] button').click()
        expect(self.page.locator("#check")).to_be_enabled()
        self.assertEqual(self.page.evaluate("state().history.length"),1)
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#heroLibrary")).to_be_hidden()
        self.page.locator("#heroMemoryOpen").click()
        self.page.locator("#libraryMode").select_option("due")
        expect(self.page.locator("#librarySummary")).to_have_text("0 материалов")

    def test_stem_library_models_and_free_labs(self):
        self.select_hero("Iron Man")
        self.page.locator("#heroLabsOpen").click()
        expect(self.page.locator("#librarySummary")).to_have_text("49 материалов",timeout=15000)
        self.page.locator('[data-free-lab="equation"]').click()
        expect(self.page.locator("#libraryPreview")).to_be_visible()
        expect(self.page.locator("#libraryPreview input")).to_have_count(4)
        self.page.locator("#libraryMode").select_option("trace")
        expect(self.page.locator("#librarySummary")).to_have_text("21 материалов")
        self.page.locator("#libraryMode").select_option("graph")
        expect(self.page.locator("#librarySummary")).to_have_text("23 материалов")
        self.page.locator("#libraryMode").select_option("triangle")
        expect(self.page.locator("#librarySummary")).to_have_text("5 материалов")
        self.page.locator("#lang").select_option("kk")
        expect(self.page.locator("#libraryTitle")).to_have_text("STEM зертханалары")
        self.page.set_viewport_size({"width":320,"height":800})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.assertEqual(self.page.evaluate("state().history.length"),0)

    def test_free_stem_models_and_interactions_without_scoring(self):
        self.select_hero("Iron Man")
        self.page.locator("#heroLabsOpen").click()
        expect(self.page.locator("#librarySummary")).to_have_text("49 материалов",timeout=15000)
        expect(self.page.locator("[data-free-lab]")).to_have_count(8)
        self.assertEqual(self.page.evaluate("quadraticFacts(1,-2,-3)"),{"vertex":[1,-4],"roots":[-1,3]})
        self.assertEqual(self.page.evaluate("diceOutcomes(7).filter(x=>x.hit).length"),6)
        self.assertEqual(self.page.evaluate("descriptiveFacts([2,4,4,7,8])"),{"mean":5,"median":4,"range":6})
        self.assertEqual(self.page.evaluate("bubbleFrames([5,1,4,2,3]).at(-1).values"),[1,2,3,4,5])
        self.assertEqual(self.page.evaluate("binaryFrames([2,5,8,11,14,17,20],14).at(-1).mid"),4)
        self.assertEqual(self.page.evaluate("binaryFrames([2,5,8],9).at(-1).mid"),-1)
        for name in ("quadratic","probability","statistics","bubble","binary","stackQueue"):
            self.page.locator('[data-free-lab="'+name+'"]').click()
            expect(self.page.locator('[data-lab-output="'+name+'"]')).to_be_visible()
        self.page.locator("#libraryPreview button").filter(has_text="Извлечь").click()
        expect(self.page.locator("#libraryPreview")).to_contain_text("LIFO 3 · FIFO 1")
        self.page.set_viewport_size({"width":320,"height":800})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.assertEqual(self.page.evaluate("state().history.length"),0)
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")

    def test_hero_stages_and_local_family_analytics(self):
        self.select_hero("Iron Man")
        self.assertEqual(self.page.evaluate("[0,99,100,299,300,1000].map(x=>heroStage(x).index)"),[0,0,1,1,2,3])
        self.answer_math("7/8")
        expect(self.page.locator("#heroEvolution")).to_contain_text("90")
        self.page.locator("#heroFamilyOpen").click()
        expect(self.page.locator("#familyAnalyticsMetrics")).to_contain_text("1/1301")
        self.assertEqual(self.page.evaluate("familyReport(state()).indCorrect"),1)
        other=self.page.evaluate("profiles.find(p=>p[1]==='Black Widow')[0]")
        self.page.locator("#familyAnalyticsProfile").select_option(other)
        expect(self.page.locator("#familyAnalyticsMetrics")).to_contain_text("0/1301")
        expect(self.page.locator("#who")).to_have_text("Iron Man")
        self.assertEqual(self.page.evaluate("state().history.length"),1)
        self.page.locator("#lang").select_option("en")
        expect(self.page.locator("#familyAnalyticsTitle")).to_have_text("Family analytics")
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        expect(self.page.locator("#familyAnalytics")).to_be_hidden()

    def test_progress_backup_roundtrip_preserves_all_local_profiles(self):
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        self.page.locator("#familyRouteSelect").select_option("grade6")
        self.page.locator("#lang").select_option("kk")
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        self.answer_math("1")
        self.page.locator("#logout").click()
        self.page.locator("#familyBackup summary").click()
        with self.page.expect_download() as pending:
            self.page.locator("#backupExport").click()
        download=pending.value
        payload=json.loads(download.path().read_text(encoding="utf-8"))
        self.assertEqual(payload["format"],"intenkit-family-progress")
        self.assertEqual(len(payload["profiles"]),2)
        self.assertEqual(payload["profiles"]["iron-man"]["familyRoute"],"grade6")
        self.assertEqual(payload["profiles"]["iron-man"]["lang"],"kk")
        self.page.evaluate("localStorage.removeItem(key)")
        self.page.reload()
        self.page.locator("#familyBackup summary").click()
        self.page.locator("#backupFile").set_input_files({"name":"progress.json","mimeType":"application/json","buffer":json.dumps(payload).encode()})
        expect(self.page.locator("#backupRestore")).to_be_enabled()
        self.page.once("dialog",lambda d:d.dismiss())
        self.page.locator("#backupRestore").click()
        self.assertEqual(self.page.evaluate("Object.keys(store).length"),0)
        self.page.once("dialog",lambda d:d.accept())
        self.page.locator("#backupRestore").click()
        expect(self.page.locator("#backupStatus")).to_contain_text("Прогресс восстановлен")
        self.page.reload()
        self.select_hero("Iron Man")
        expect(self.page.locator("#xpValue")).to_have_text("10 XP")
        expect(self.page.locator("#lang")).to_have_value("kk")
        self.assertEqual(self.page.evaluate("state().history.length"),1)
        self.page.locator("#logout").click()
        self.select_hero("Black Widow")
        self.assertEqual(self.page.evaluate("state().history.length"),1)
        expect(self.page.locator("#xpValue")).to_have_text("0 XP")

    def test_backup_rejects_malformed_and_storage_failure_without_overwrite(self):
        self.select_hero("Iron Man")
        self.answer_math("7/8")
        self.page.locator("#logout").click()
        self.page.locator("#familyBackup summary").click()
        before=self.page.evaluate("localStorage.getItem(key)")
        payload=self.page.evaluate("JSON.parse(JSON.stringify(makeProgressBackup()))")
        broken=dict(payload,version=999)
        for body in (b"not json",json.dumps(broken).encode(),b'{"format":"intenkit-family-progress","version":1,"createdAt":"2026-12-10T00:00:00Z","profiles":{"__proto__":{}}}'):
            self.page.locator("#backupFile").set_input_files({"name":"broken.json","mimeType":"application/json","buffer":body})
            expect(self.page.locator("#backupStatus")).to_contain_text("Копия отклонена")
            expect(self.page.locator("#backupRestore")).to_be_disabled()
            self.assertEqual(self.page.evaluate("localStorage.getItem(key)"),before)
        payload["profiles"]={}
        self.page.locator("#backupFile").set_input_files({"name":"valid.json","mimeType":"application/json","buffer":json.dumps(payload).encode()})
        expect(self.page.locator("#backupRestore")).to_be_enabled()
        # Use an explicit block: Playwright otherwise executes the returned
        # assigned function during evaluate, before the restore is exercised.
        self.page.evaluate("""() => {
            window.originalSetItem = Storage.prototype.setItem;
            Storage.prototype.setItem = function() {
                throw new DOMException("Simulated quota exhaustion", "QuotaExceededError");
            };
        }""")
        try:
            self.page.once("dialog",lambda d:d.accept())
            self.page.locator("#backupRestore").click()
            expect(self.page.locator("#backupStatus")).to_contain_text("Текущий прогресс не изменён")
            self.assertEqual(self.page.evaluate("localStorage.getItem(key)"),before)
            self.assertEqual(self.page.evaluate("Object.keys(store).length"),1)
            expect(self.page.locator("#backupRestore")).to_be_enabled()
        finally:
            self.page.evaluate("() => { Storage.prototype.setItem = window.originalSetItem; delete window.originalSetItem; }")
        # The same validated backup remains available after storage recovers.
        self.page.once("dialog",lambda d:d.accept())
        self.page.locator("#backupRestore").click()
        expect(self.page.locator("#backupStatus")).to_contain_text("Прогресс восстановлен")
        self.assertEqual(self.page.evaluate("localStorage.getItem(key)"),"{}")
        self.assertEqual(self.page.evaluate("Object.keys(store).length"),0)

    def test_family_release_responsive_language_matrix(self):
        self.select_hero("Iron Man")
        self.page.locator("#heroGalaxyOpen").click()
        expect(self.page.locator("#galaxyStatus")).to_contain_text("1301",timeout=15000)
        self.page.locator("#heroLabsOpen").click()
        self.page.locator("#heroFamilyOpen").click()
        for lang in ("ru","kk","en"):
            self.page.locator("#lang").select_option(lang)
            for width in (320,375,768,1024,1920):
                self.page.set_viewport_size({"width":width,"height":900})
                self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),width,(lang,width))
                expect(self.page.locator("#questionPanel")).to_be_visible()
        self.assertEqual(self.page.evaluate("state().history.length"),0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
