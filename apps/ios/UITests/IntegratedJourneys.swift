import XCTest

/// These tests require the real FastAPI + migrated PostgreSQL + deterministic-provider worker.
/// CI sets LL_UI_BACKEND=1; local UI smoke tests can run without services.
@MainActor final class IntegratedJourneys:XCTestCase {
    var app:XCUIApplication!
    var subject:String!
    override func setUpWithError() throws {
        // XCTest's Objective-C abort does not unwind suspended Swift async bodies.
        // Explicit thrown failures below keep one test's polling inside its own lifetime.
        continueAfterFailure=true
        guard ProcessInfo.processInfo.environment["LL_UI_BACKEND"] == "1" else { throw XCTSkip("Requires LL_UI_BACKEND=1 and real loopback backend; not integration evidence when skipped.") }
        subject="ui-"+UUID().uuidString.lowercased()
        app=XCUIApplication();app.launchArguments=["--uitesting"];app.launchEnvironment["LL_UI_SUBJECT"]=subject
    }
    override func tearDownWithError() throws {
        if let app {
            if (testRun?.failureCount ?? 0)>0 { print("Native failure hierarchy: \(app.debugDescription)");let attachment=XCTAttachment(screenshot:app.screenshot());attachment.lifetime = .keepAlways;add(attachment) }
            app.terminate()
        }
    }
    enum JourneyFailure:Error { case expectation(String) }
    func require(_ condition:Bool,_ message:String="Required UI condition failed",file:StaticString=#filePath,line:UInt=#line) throws {
        guard condition else { XCTFail(message,file:file,line:line);throw JourneyFailure.expectation(message) }
    }
    func api(_ method:String="GET",_ path:String,body:[String:Any]?=nil) async throws -> Any {
        var request=URLRequest(url:URL(string:"http://127.0.0.1:8000"+path)!)
        request.httpMethod=method;request.timeoutInterval=15
        request.setValue("Bearer dev:"+subject,forHTTPHeaderField:"Authorization")
        request.setValue(UUID().uuidString,forHTTPHeaderField:"Idempotency-Key")
        if let body { request.httpBody=try JSONSerialization.data(withJSONObject:body);request.setValue("application/json",forHTTPHeaderField:"Content-Type") }
        let (data,response)=try await URLSession.shared.data(for:request)
        let status=(response as? HTTPURLResponse)?.statusCode ?? 0
        try require((200..<300).contains(status),"\(method) \(path) returned \(status): \(String(data:data,encoding:.utf8) ?? "")")
        return try JSONSerialization.jsonObject(with:data)
    }
    func preferences() async throws -> [String:Any] { try await api("GET","/v1/preferences") as! [String:Any] }
    func configure(_ modules:[String]) async throws {
        let preferences=try await preferences()
        _=try await api("PATCH","/v1/preferences",body:["expected_revision":preferences["revision"]!,"enabled_modules":modules,"ai_consent":true,"microphone_consent":true])
    }
    func cycle(_ modules:[String],senseID:String="demo-like-sense") async throws -> String {
        try await configure(modules)
        let preferences=try await preferences()
        let response=try await api("POST","/v1/cycles",body:["sense_id":senseID,"expected_preference_revision":preferences["revision"]!]) as! [String:Any]
        return response["id"] as! String
    }
    func launchAndResume(_ skill:String) throws {
        app.launch()
        try require(app.buttons["resume-cycle"].waitForExistence(timeout:15));app.buttons["resume-cycle"].tap()
        if app.buttons["Begin practice"].waitForExistence(timeout:3) { app.buttons["Begin practice"].tap() }
        let button=app.buttons["cycle-module-"+skill]
        try require(button.waitForExistence(timeout:10))
        if !button.isHittable { app.swipeUp() }
        button.tap()
    }
    func setModule(_ skill:String,enabled:Bool) async throws {
        let control=app.switches["module-"+skill]
        try require(control.waitForExistence(timeout:5))
        for _ in 0..<5 where !control.isHittable { app.swipeDown() }
        try require(control.isHittable,"Switch \(skill) is not visible")
        let requested=enabled ? "1" : "0"
        for _ in 0..<3 {
            if (control.value as? String)==requested { return }
            // SwiftUI exposes both a row and a nested UISwitch. Use the native
            // switch's coordinates to avoid XCTest choosing the row's hit point.
            let nativeSwitch=control.switches.firstMatch
            if nativeSwitch.exists {
                nativeSwitch.coordinate(withNormalizedOffset:CGVector(dx:0.5,dy:0.5)).tap()
            } else {
                control.coordinate(withNormalizedOffset:CGVector(dx:0.9,dy:0.5)).tap()
            }
            let changed=XCTNSPredicateExpectation(predicate:NSPredicate(format:"value == %@",requested),object:control)
            // A missed tap may be retried only while the requested state is absent.
            // XCTWaiter does not record a test failure for an intermediate timeout.
            if await XCTWaiter.fulfillment(of:[changed],timeout:3) == .completed { return }
        }
        try require((control.value as? String)==requested,"Switch \(skill) did not change to \(enabled)")
    }
    func testAllSixteenModuleSelectionsPersistAndEmptyLeavesFreeConversation() async throws {
        _=try await preferences();app.launch()
        try require(app.tabBars.buttons["Settings"].waitForExistence(timeout:15));app.tabBars.buttons["Settings"].tap()
        let skills=["listening","reading","speaking","writing"]
        for bits in 0..<16 {
            let selected=skills.enumerated().compactMap { bits & (1 << $0.offset) != 0 ? $0.element : nil }
            for (offset,skill) in skills.enumerated() {
                try await setModule(skill,enabled:bits & (1 << offset) != 0)
            }
            let save=app.buttons["save-preferences"]
            for _ in 0..<5 where !save.isHittable { app.swipeUp() }
            try require(save.isHittable);save.tap()
            var persisted=false
            for _ in 0..<40 {
                if (try await preferences()["enabled_modules"] as? [String]) == selected { persisted=true;break }
                try await Task.sleep(for:.milliseconds(250))
            }
            try require(persisted,"Selection \(bits) was not acknowledged")
            for _ in 0..<5 where !app.switches["module-listening"].isHittable { app.swipeDown() }
        }
        // Verify empty state after a full restart and independent conversation availability.
        try await configure([]);app.terminate();app.launch()
        try require(app.staticTexts.containing(NSPredicate(format:"label CONTAINS 'Structured practice is paused'")).firstMatch.waitForExistence(timeout:15))
        app.tabBars.buttons["Practice"].tap()
        try require(app.buttons["Free AI conversation"].exists)
    }
    func testPreferenceChangeOffersOriginalScopeAndKeepsServerSnapshot() async throws {
        let id=try await cycle(["reading","writing"])
        try await configure(["reading"])
        app.launch();try require(app.buttons["resume-cycle"].waitForExistence(timeout:15));app.buttons["resume-cycle"].tap()
        try require(app.buttons["Continue original requirements"].waitForExistence(timeout:5));app.buttons["Continue original requirements"].tap()
        try require(app.buttons["cycle-module-writing"].waitForExistence(timeout:10))
        let saved=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        XCTAssertEqual(saved["required_modules"] as? [String],["reading","writing"])
    }
    func testReadingAssistanceCancelRevealReplacementAndRestart() async throws {
        _=try await cycle(["reading"]);try launchAndResume("reading")
        let flag=app.buttons["flag-item"]
        for _ in 0..<6 where !flag.isHittable { app.swipeUp() }
        try require(flag.waitForExistence(timeout:10));flag.tap()
        app.alerts.buttons["Cancel"].tap()
        try require(!app.otherElements["assistance-state"].exists)
        flag.tap();app.alerts.buttons["Continue"].tap()
        let replacement=app.buttons["Continue with replacement"]
        try require(replacement.waitForExistence(timeout:10));replacement.tap()
        try require(app.staticTexts["item-position"].waitForExistence(timeout:10))
        try await finishReceptive(listening:false)
        app.terminate();app.launch()
        try require(app.tabBars.buttons["Progress"].waitForExistence(timeout:15));app.tabBars.buttons["Progress"].tap()
        try require(app.staticTexts["mastery-scope"].waitForExistence(timeout:10))
        try require(app.staticTexts["Mastered in selected skills, 1"].exists)
        try require(app.staticTexts["Mastered across all four skills, 0"].exists)
    }
    func testWritingSubmissionPendingFeedbackAndSeparateRevision() async throws {
        _=try await cycle(["writing"]);try launchAndResume("writing")
        let editor=app.textViews["Writing response"]
        try require(editor.waitForExistence(timeout:10));editor.tap();editor.typeText("I like this because it is useful.")
        app.swipeUp()
        let submit=app.buttons["Submit for assessment"];try require(submit.waitForExistence(timeout:5));submit.tap()
        let poll=app.buttons["Check assessment"];try require(poll.waitForExistence(timeout:10))
        for _ in 0..<15 {
            if app.staticTexts["Content and reasoning"].exists { break }
            if poll.exists { try tapPracticeControl(poll) }
            try await Task.sleep(for:.seconds(1))
        }
        try require(app.staticTexts["Content and reasoning"].exists)
        try require(app.staticTexts["Vocabulary usage"].exists)
        try require(app.buttons["Write a separate revision"].exists)
    }
    func testSpeakingTwoIndependentUsesThenEarlyEndIsNotPerfect() async throws {
        let id=try await cycle(["speaking"]);try launchAndResume("speaking")
        let start=app.buttons["Start conversation"];try require(start.waitForExistence(timeout:10));start.tap()
        let debug=app.buttons["Development text transport"]
        try require(debug.waitForExistence(timeout:10));debug.tap()
        for response in ["First independent structural response.","Second different structural response."] {
            let field=app.descendants(matching:.any).matching(identifier:"development-transcript").firstMatch
            if !field.isHittable { app.swipeUp() }
            try require(field.waitForExistence(timeout:5));field.tap();field.typeText(response)
            let submit=app.buttons["Submit development transcript"]
            if !submit.isHittable { app.swipeUp() }
            submit.tap()
            try await Task.sleep(for:.seconds(1))
        }
        let end=app.buttons["End practice"];if !end.isHittable { app.swipeUp() };end.tap()
        let confirm=app.sheets.buttons["End practice"];try require(confirm.waitForExistence(timeout:5));confirm.tap()
        try await Task.sleep(for:.seconds(1))
        let result=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        let modules=result["results"] as! [[String:Any]]
        let score=try XCTUnwrap(modules.first?["score"] as? [String:Int])
        XCTAssertEqual(score["numerator"],2);XCTAssertEqual(score["denominator"],3)
    }

    func testInterruptedSpeakingPreservesCommittedUseAndRequiresResume() async throws {
        let id=try await cycle(["speaking"]);try launchAndResume("speaking")
        try tapVisible(app.buttons["Start conversation"])
        try tapVisible(app.buttons["Development text transport"])
        let field=app.descendants(matching:.any).matching(identifier:"development-transcript").firstMatch
        try tapVisible(field);field.typeText("One independent response before interruption.")
        try tapVisible(app.buttons["Submit development transcript"])
        try require(app.staticTexts["Independent successes: 1 / 3"].waitForExistence(timeout:10))
        try require(app.staticTexts["Assessable opportunities: 1"].exists)
        let started=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        try require(started["state"] as? String == "active","Starting guided speaking must activate its cycle")
        try require((started["results"] as? [[String:Any]])?.isEmpty == true,"One committed use is not a terminal module result")
        app.terminate()
        try launchAndResume("speaking")
        try require(app.buttons["Resume conversation"].waitForExistence(timeout:15))
        try require(app.staticTexts["Independent successes: 1 / 3"].exists)
        try require(app.staticTexts["Assessable opportunities: 1"].exists)
        let record=app.buttons["Record response"]
        try require(record.exists && !record.isEnabled,"A recovered session must require explicit resume before recording")
        let before=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        // Pausing a conversation leaves the unfinished parent cycle active; it must
        // neither revert to ready nor acquire an assessment from the interruption.
        try require(before["state"] as? String == "active")
        try require(before["required_modules"] as? [String] == ["speaking"])
        try require((before["results"] as? [[String:Any]])?.isEmpty == true)
        try tapVisible(app.buttons["Resume conversation"])
        for _ in 0..<40 where !record.isEnabled { try await Task.sleep(for:.milliseconds(250)) }
        try require(record.isEnabled,"Explicit resume must acknowledge an active conversation before recording")
        try require(!app.buttons["Resume conversation"].exists)
        try require(app.staticTexts["Independent successes: 1 / 3"].exists)
        try require(app.staticTexts["Assessable opportunities: 1"].exists)
    }

    func testVocabularyFiltersAndDarkAppearanceNavigation() async throws {
        _=try await preferences()
        app.launchArguments += ["-AppleInterfaceStyle", "Dark"]
        app.launch()
        try require(app.tabBars.buttons["Vocabulary"].waitForExistence(timeout:15))
        for tab in ["Today", "Practice", "Progress", "Settings", "Vocabulary"] {
            app.tabBars.buttons[tab].tap()
            let image=XCTAttachment(screenshot:app.screenshot())
            image.name="Dark appearance — \(tab)";image.lifetime = .keepAlways;add(image)
        }
        try tapVisible(app.buttons["vocabulary-filters"])
        try require(app.navigationBars["Vocabulary filters"].waitForExistence(timeout:5))
        try tapVisible(app.buttons["Reset filters"])
        try tapVisible(app.buttons["Done"])
        try require(app.searchFields.firstMatch.waitForExistence(timeout:5))
        app.searchFields.firstMatch.tap();app.searchFields.firstMatch.typeText("no-such-vocabulary-123")
        try require(app.staticTexts["No matching words"].waitForExistence(timeout:5))
        let clear=app.searchFields.firstMatch.buttons["Clear text"]
        try require(clear.exists);clear.tap()
        try require(!app.staticTexts["No matching words"].exists)
    }

    func testLargeTypeSettingsRemainUsableWithNamedControls() async throws {
        _=try await preferences()
        app.launchArguments += ["-UIPreferredContentSizeCategoryName","UICTContentSizeCategoryAccessibilityXXXL"]
        app.launch();try require(app.tabBars.buttons["Settings"].waitForExistence(timeout:15));app.tabBars.buttons["Settings"].tap()
        try require(app.switches["module-listening"].waitForExistence(timeout:5))
        let save=app.buttons["save-preferences"]
        for _ in 0..<12 where !save.isHittable { app.swipeUp() }
        try require(save.isHittable)
        // VoiceOver physical-device traversal remains a separate release gate.
    }

    func tapVisible(_ element:XCUIElement,up:Bool=true) throws {
        try require(element.waitForExistence(timeout:15))
        for _ in 0..<12 where !element.isHittable { if up { app.swipeUp() } else { app.swipeDown() } }
        try require(element.isHittable);element.tap()
    }

    func tapPracticeControl(
        _ element: XCUIElement,
        above footer: XCUIElement? = nil,
        file: StaticString = #filePath,
        line: UInt = #line
    ) throws {
        let navigationBar = app.navigationBars.firstMatch
        let tabBar = app.tabBars.firstMatch
        for _ in 0..<12 {
            let top = navigationBar.exists ? navigationBar.frame.maxY : app.frame.minY
            let bottom = tabBar.exists ? tabBar.frame.minY : app.frame.maxY
            let lowerEdge: CGFloat
            if let footer, footer.exists {
                lowerEdge = min(bottom, footer.frame.minY)
            } else {
                lowerEdge = bottom
            }
            var scrollUp = true
            if element.exists {
                let center = element.frame.midY
                // A hittable row can still have its tap point under a fixed action.
                if element.isEnabled && element.isHittable && center > top + 12 && center < lowerEdge - 12 {
                    element.tap()
                    return
                }
                scrollUp = center >= top + 12
            }
            // Small drags also bring lazily loaded Form rows into the hierarchy.
            let upper = app.coordinate(withNormalizedOffset: CGVector(dx: 0.8, dy: 0.35))
            let lower = app.coordinate(withNormalizedOffset: CGVector(dx: 0.8, dy: 0.61))
            let start = scrollUp ? lower : upper
            let end = scrollUp ? upper : lower
            start.press(forDuration: 0.05, thenDragTo: end)
        }
        try require(false, "Practice control could not be reached: \(element)", file: file, line: line)
    }

    func finishReceptive(listening:Bool) async throws {
        for item in 0..<3 {
            let position = app.staticTexts["item-position"]
            let nextItem = XCTNSPredicateExpectation(
                predicate: NSPredicate(format: "label == %@", "Item \(item + 1) of 3"),
                object: position
            )
            try require(await XCTWaiter.fulfillment(of: [nextItem], timeout: 15) == .completed)
            if listening {
                try tapVisible(app.buttons["Play audio"],up:false)
                try require(app.buttons["answer-0-0"].waitForExistence(timeout:15))
            }
            let submit = app.buttons["Submit answers"]
            for question in 0..<3 {
                let answer = app.buttons["answer-\(question)-0"]
                try tapPracticeControl(answer, above: submit)
                try require(answer.isSelected, "Answer \(question + 1) must be selected before submission")
            }
            try tapVisible(submit)
            let next=app.buttons[item<2 ? "Next item" : "Complete module"]
            try tapVisible(next)
            if item==2 {
                try require(app.alerts.buttons["OK"].waitForExistence(timeout:10));app.alerts.buttons["OK"].tap()
            }
        }
    }
    func testCompleteAllFourStructuralModulesAgainstRealBackend() async throws {
        let id=try await cycle(["listening","reading","speaking","writing"],senseID:"structural-tone-sense")
        try launchAndResume("listening")
        try await finishReceptive(listening:true)
        app.navigationBars.buttons.firstMatch.tap()
        try tapVisible(app.buttons["cycle-module-reading"])
        try await finishReceptive(listening:false)
        app.navigationBars.buttons.firstMatch.tap()
        try tapVisible(app.buttons["cycle-module-speaking"])
        try tapVisible(app.buttons["Start conversation"])
        try tapVisible(app.buttons["Development text transport"])
        for response in ["Independent structural utterance one.","A distinct structural utterance two.","Third independent structural utterance."] {
            let field=app.descendants(matching:.any).matching(identifier:"development-transcript").firstMatch
            try tapVisible(field);field.typeText(response)
            try tapVisible(app.buttons["Submit development transcript"])
            try await Task.sleep(for:.seconds(1))
        }
        try require(app.staticTexts.containing(NSPredicate(format:"label CONTAINS 'Practice ended'")).firstMatch.waitForExistence(timeout:10))
        app.navigationBars.buttons.firstMatch.tap()
        try tapVisible(app.buttons["cycle-module-writing"])
        let editor=app.textViews["Writing response"];try tapVisible(editor);editor.typeText("fixture-token is appropriate because this is a structural test.")
        try tapVisible(app.buttons["Submit for assessment"])
        for _ in 0..<20 {
            if app.staticTexts["Content and reasoning"].exists { break }
            let poll=app.buttons["Check assessment"]
            if poll.waitForExistence(timeout:2) { try tapPracticeControl(poll) }
            try await Task.sleep(for:.seconds(1))
        }
        try require(app.staticTexts["Content and reasoning"].exists)
        let canonical=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        XCTAssertEqual(canonical["state"] as? String,"completed")
        XCTAssertEqual(canonical["required_modules"] as? [String],["listening","reading","speaking","writing"])
        let result=try XCTUnwrap(canonical["result"] as? [String:Any])
        let score=try XCTUnwrap(result["score"] as? [String:Int])
        XCTAssertEqual(score["numerator"],score["denominator"])
        // Synthetic tone proves transport/player/state integration, never Mandarin quality.
    }

    func testStarterDraftsExerciseFourModulesWithoutFormalProgress() async throws {
        // This path deliberately works even with every formal module disabled.
        try await configure([])
        let before=try await api("GET","/v1/progress") as! [String:Any]
        app.launch()
        try tapVisible(app.buttons["starter-practice-link"])
        let loaded=XCTNSPredicateExpectation(predicate:NSPredicate(format:"label CONTAINS '50 entries loaded'"),object:app.staticTexts["starter-entry-count"])
        try require(await XCTWaiter.fulfillment(of:[loaded],timeout:15) == .completed,"All 50 starter entries must finish loading")
        try tapVisible(app.buttons["starter-entry-e000601"])
        try tapVisible(app.buttons["starter-module-reading"])
        try require(app.staticTexts["starter-reading-passage"].waitForExistence(timeout:10))
        try require(app.staticTexts.matching(identifier:"starter-question").count==1)
        try tapVisible(app.buttons["starter-answer-0"])
        try tapPracticeControl(app.buttons["starter-check-answer"])
        try require(app.staticTexts["starter-answer-result"].waitForExistence(timeout:10))
        XCTAssertEqual(app.staticTexts["starter-answer-result"].label,"Correct")
        app.navigationBars.buttons.firstMatch.tap()

        try tapVisible(app.buttons["starter-module-writing"])
        try require(app.staticTexts["starter-writing-task"].waitForExistence(timeout:10))
        XCTAssertTrue(app.staticTexts["starter-writing-task"].label.contains("address"))
        XCTAssertFalse(app.staticTexts["starter-reference"].exists)
        let response=app.textViews["starter-response"]
        try tapVisible(response);response.typeText("I will contact my friend because I need the address.")
        try tapVisible(app.buttons["starter-self-review"])
        try require(app.staticTexts["starter-reference"].waitForExistence(timeout:10))
        app.navigationBars.buttons.firstMatch.tap()

        try tapVisible(app.buttons["starter-module-speaking"])
        try require(app.staticTexts["starter-speaking-scenario"].waitForExistence(timeout:10))
        XCTAssertTrue(app.staticTexts["starter-speaking-scenario"].label.contains("homework"))
        let record=app.buttons["starter-record-response"]
        try require(record.waitForExistence(timeout:5))
        XCTAssertFalse(record.isEnabled,"Local microphone consent is required before recording")
        // Microphone capture is checked on a physical phone; use the allowed text rehearsal here.
        let speaking=app.textViews["starter-response"]
        try tapVisible(speaking);speaking.typeText("I will contact Xiaowang to ask about homework.")
        try tapVisible(app.buttons["starter-self-review"])
        try require(app.staticTexts["starter-reference"].waitForExistence(timeout:10))
        app.navigationBars.buttons.firstMatch.tap()

        try tapVisible(app.buttons["starter-module-listening"])
        let play=app.buttons["starter-play-audio"]
        try tapVisible(play)
        let played=XCTNSPredicateExpectation(predicate:NSPredicate(format:"label CONTAINS 'Replay listening audio'"),object:play)
        try require(await XCTWaiter.fulfillment(of:[played],timeout:15) == .completed,"Starter MP3 must download and start playing")
        try tapVisible(app.buttons["starter-answer-0"])
        try tapPracticeControl(app.buttons["starter-check-answer"])
        try require(app.staticTexts["starter-answer-result"].waitForExistence(timeout:10))
        XCTAssertEqual(app.staticTexts["starter-answer-result"].label,"Correct")
        let after=try await api("GET","/v1/progress") as! [String:Any]
        XCTAssertEqual(try JSONSerialization.data(withJSONObject:before,options:.sortedKeys),try JSONSerialization.data(withJSONObject:after,options:.sortedKeys),"Starter rehearsal cannot change formal progress")
    }

}
