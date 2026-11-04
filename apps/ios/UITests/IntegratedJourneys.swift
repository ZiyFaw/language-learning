import XCTest

/// These tests require the real FastAPI + migrated PostgreSQL + deterministic-provider worker.
/// CI sets LL_UI_BACKEND=1; local UI smoke tests can run without services.
@MainActor final class IntegratedJourneys:XCTestCase {
    var app:XCUIApplication!
    var subject:String!
    override func setUpWithError() throws {
        continueAfterFailure=false
        guard ProcessInfo.processInfo.environment["LL_UI_BACKEND"] == "1" else { throw XCTSkip("Requires LL_UI_BACKEND=1 and real loopback backend; not integration evidence when skipped.") }
        subject="ui-"+UUID().uuidString.lowercased()
        app=XCUIApplication();app.launchArguments=["--uitesting"];app.launchEnvironment["LL_UI_SUBJECT"]=subject
    }
    override func tearDownWithError() throws {
        if let app {
            if testRun?.hasSucceeded == false { print("Native failure hierarchy: \(app.debugDescription)");let attachment=XCTAttachment(screenshot:app.screenshot());attachment.lifetime = .keepAlways;add(attachment) }
            app.terminate()
        }
    }
    func api(_ method:String="GET",_ path:String,body:[String:Any]?=nil) async throws -> Any {
        var request=URLRequest(url:URL(string:"http://127.0.0.1:8000"+path)!)
        request.httpMethod=method;request.timeoutInterval=15
        request.setValue("Bearer dev:"+subject,forHTTPHeaderField:"Authorization")
        request.setValue(UUID().uuidString,forHTTPHeaderField:"Idempotency-Key")
        if let body { request.httpBody=try JSONSerialization.data(withJSONObject:body);request.setValue("application/json",forHTTPHeaderField:"Content-Type") }
        let (data,response)=try await URLSession.shared.data(for:request)
        let status=(response as? HTTPURLResponse)?.statusCode ?? 0
        XCTAssertTrue((200..<300).contains(status),"\(method) \(path) returned \(status): \(String(data:data,encoding:.utf8) ?? "")")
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
    func launchAndResume(_ skill:String) {
        app.launch()
        XCTAssertTrue(app.buttons["resume-cycle"].waitForExistence(timeout:15));app.buttons["resume-cycle"].tap()
        if app.buttons["Begin practice"].waitForExistence(timeout:3) { app.buttons["Begin practice"].tap() }
        let button=app.buttons["cycle-module-"+skill]
        XCTAssertTrue(button.waitForExistence(timeout:10))
        if !button.isHittable { app.swipeUp() }
        button.tap()
    }
    func testAllSixteenModuleSelectionsPersistAndEmptyLeavesFreeConversation() async throws {
        _=try await preferences();app.launch()
        XCTAssertTrue(app.tabBars.buttons["Settings"].waitForExistence(timeout:15));app.tabBars.buttons["Settings"].tap()
        let skills=["listening","reading","speaking","writing"]
        for bits in 0..<16 {
            let selected=skills.enumerated().compactMap { bits & (1 << $0.offset) != 0 ? $0.element : nil }
            for (offset,skill) in skills.enumerated() {
                let control=app.switches["module-"+skill]
                if !control.isHittable { app.swipeDown() }
                XCTAssertTrue(control.waitForExistence(timeout:3))
                let enabled=(control.value as? String)=="1"
                if enabled != (bits & (1 << offset) != 0) { control.tap() }
            }
            let save=app.buttons["save-preferences"]
            for _ in 0..<5 where !save.isHittable { app.swipeUp() }
            XCTAssertTrue(save.isHittable);save.tap()
            var persisted=false
            for _ in 0..<40 {
                if (try await preferences()["enabled_modules"] as? [String]) == selected { persisted=true;break }
                try await Task.sleep(for:.milliseconds(250))
            }
            XCTAssertTrue(persisted,"Selection \(bits) was not acknowledged")
            for _ in 0..<5 where !app.switches["module-listening"].isHittable { app.swipeDown() }
        }
        // Verify empty state after a full restart and independent conversation availability.
        try await configure([]);app.terminate();app.launch()
        XCTAssertTrue(app.staticTexts.containing(NSPredicate(format:"label CONTAINS 'Structured practice is paused'")).firstMatch.waitForExistence(timeout:15))
        app.tabBars.buttons["Practice"].tap()
        XCTAssertTrue(app.buttons["Free AI conversation"].exists)
    }
    func testPreferenceChangeOffersOriginalScopeAndKeepsServerSnapshot() async throws {
        let id=try await cycle(["reading","writing"])
        try await configure(["reading"])
        app.launch();XCTAssertTrue(app.buttons["resume-cycle"].waitForExistence(timeout:15));app.buttons["resume-cycle"].tap()
        XCTAssertTrue(app.buttons["Continue original requirements"].waitForExistence(timeout:5));app.buttons["Continue original requirements"].tap()
        XCTAssertTrue(app.buttons["cycle-module-writing"].waitForExistence(timeout:10))
        let saved=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        XCTAssertEqual(saved["required_modules"] as? [String],["reading","writing"])
    }
    func testReadingAssistanceCancelRevealReplacementAndRestart() async throws {
        _=try await cycle(["reading"]);launchAndResume("reading")
        let flag=app.buttons["flag-item"]
        for _ in 0..<6 where !flag.isHittable { app.swipeUp() }
        XCTAssertTrue(flag.waitForExistence(timeout:10));flag.tap()
        app.alerts.buttons["Cancel"].tap()
        XCTAssertFalse(app.otherElements["assistance-state"].exists)
        flag.tap();app.alerts.buttons["Continue"].tap()
        let replacement=app.buttons["Continue with replacement"]
        XCTAssertTrue(replacement.waitForExistence(timeout:10));replacement.tap()
        XCTAssertTrue(app.staticTexts["item-position"].waitForExistence(timeout:10))
        try await finishReceptive(listening:false)
        app.terminate();app.launch()
        XCTAssertTrue(app.tabBars.buttons["Progress"].waitForExistence(timeout:15));app.tabBars.buttons["Progress"].tap()
        XCTAssertTrue(app.staticTexts["Mastery scope"].waitForExistence(timeout:10))
    }
    func testWritingSubmissionPendingFeedbackAndSeparateRevision() async throws {
        _=try await cycle(["writing"]);launchAndResume("writing")
        let editor=app.textViews["Writing response"]
        XCTAssertTrue(editor.waitForExistence(timeout:10));editor.tap();editor.typeText("I like this because it is useful.")
        app.swipeUp()
        let submit=app.buttons["Submit for assessment"];XCTAssertTrue(submit.waitForExistence(timeout:5));submit.tap()
        let poll=app.buttons["Check assessment"];XCTAssertTrue(poll.waitForExistence(timeout:10))
        for _ in 0..<15 {
            if app.staticTexts["Content and reasoning"].exists { break }
            if poll.isHittable { poll.tap() }
            try await Task.sleep(for:.seconds(1))
        }
        XCTAssertTrue(app.staticTexts["Content and reasoning"].exists)
        XCTAssertTrue(app.staticTexts["Vocabulary usage"].exists)
        XCTAssertTrue(app.buttons["Write a separate revision"].exists)
    }
    func testSpeakingTwoIndependentUsesThenEarlyEndIsNotPerfect() async throws {
        let id=try await cycle(["speaking"]);launchAndResume("speaking")
        let start=app.buttons["Start conversation"];XCTAssertTrue(start.waitForExistence(timeout:10));start.tap()
        let debug=app.buttons["Development text transport"]
        XCTAssertTrue(debug.waitForExistence(timeout:10));debug.tap()
        for response in ["First independent structural response.","Second different structural response."] {
            let field=app.descendants(matching:.any).matching(identifier:"development-transcript").firstMatch
            if !field.isHittable { app.swipeUp() }
            XCTAssertTrue(field.waitForExistence(timeout:5));field.tap();field.typeText(response)
            let submit=app.buttons["Submit development transcript"]
            if !submit.isHittable { app.swipeUp() }
            submit.tap()
            try await Task.sleep(for:.seconds(1))
        }
        let end=app.buttons["End practice"];if !end.isHittable { app.swipeUp() };end.tap()
        let confirm=app.sheets.buttons["End practice"];XCTAssertTrue(confirm.waitForExistence(timeout:5));confirm.tap()
        try await Task.sleep(for:.seconds(1))
        let result=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        let modules=result["results"] as! [[String:Any]]
        let score=try XCTUnwrap(modules.first?["score"] as? [String:Int])
        XCTAssertEqual(score["numerator"],2);XCTAssertEqual(score["denominator"],3)
    }

    func testInterruptedSpeakingPreservesCommittedUseAndRequiresResume() async throws {
        let id=try await cycle(["speaking"]);launchAndResume("speaking")
        tapVisible(app.buttons["Start conversation"])
        tapVisible(app.buttons["Development text transport"])
        let field=app.descendants(matching:.any).matching(identifier:"development-transcript").firstMatch
        tapVisible(field);field.typeText("One independent response before interruption.")
        tapVisible(app.buttons["Submit development transcript"])
        XCTAssertTrue(app.staticTexts["Independent successes: 1 / 3"].waitForExistence(timeout:10))
        app.terminate()
        launchAndResume("speaking")
        XCTAssertTrue(app.buttons["Resume conversation"].waitForExistence(timeout:15))
        XCTAssertTrue(app.staticTexts["Independent successes: 1 / 3"].exists)
        let before=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        XCTAssertEqual(before["state"] as? String,"active")
        tapVisible(app.buttons["Resume conversation"])
        XCTAssertTrue(app.buttons["Record response"].waitForExistence(timeout:10))
        XCTAssertTrue(app.staticTexts["Independent successes: 1 / 3"].exists)
    }

    func testLargeTypeSettingsRemainUsableWithNamedControls() async throws {
        _=try await preferences()
        app.launchArguments += ["-UIPreferredContentSizeCategoryName","UICTContentSizeCategoryAccessibilityXXXL"]
        app.launch();XCTAssertTrue(app.tabBars.buttons["Settings"].waitForExistence(timeout:15));app.tabBars.buttons["Settings"].tap()
        XCTAssertTrue(app.switches["module-listening"].waitForExistence(timeout:5))
        let save=app.buttons["save-preferences"]
        for _ in 0..<12 where !save.isHittable { app.swipeUp() }
        XCTAssertTrue(save.isHittable)
        // VoiceOver physical-device traversal remains a separate release gate.
    }

    func tapVisible(_ element:XCUIElement,up:Bool=true) {
        XCTAssertTrue(element.waitForExistence(timeout:15))
        for _ in 0..<12 where !element.isHittable { if up { app.swipeUp() } else { app.swipeDown() } }
        XCTAssertTrue(element.isHittable);element.tap()
    }
    func finishReceptive(listening:Bool) async throws {
        for item in 0..<3 {
            if listening {
                tapVisible(app.buttons["Play audio"],up:false)
                XCTAssertTrue(app.buttons["answer-0-0"].waitForExistence(timeout:15))
            }
            for question in 0..<3 { tapVisible(app.buttons["answer-\(question)-0"]) }
            tapVisible(app.buttons["Submit answers"])
            let next=app.buttons[item<2 ? "Next item" : "Complete module"]
            tapVisible(next)
            if item==2 {
                XCTAssertTrue(app.alerts.buttons["OK"].waitForExistence(timeout:10));app.alerts.buttons["OK"].tap()
            }
        }
    }
    func testCompleteAllFourStructuralModulesAgainstRealBackend() async throws {
        let id=try await cycle(["listening","reading","speaking","writing"],senseID:"structural-tone-sense")
        launchAndResume("listening")
        try await finishReceptive(listening:true)
        app.navigationBars.buttons.firstMatch.tap()
        tapVisible(app.buttons["cycle-module-reading"])
        try await finishReceptive(listening:false)
        app.navigationBars.buttons.firstMatch.tap()
        tapVisible(app.buttons["cycle-module-speaking"])
        tapVisible(app.buttons["Start conversation"])
        tapVisible(app.buttons["Development text transport"])
        for response in ["Independent structural utterance one.","A distinct structural utterance two.","Third independent structural utterance."] {
            let field=app.descendants(matching:.any).matching(identifier:"development-transcript").firstMatch
            tapVisible(field);field.typeText(response)
            tapVisible(app.buttons["Submit development transcript"])
            try await Task.sleep(for:.seconds(1))
        }
        XCTAssertTrue(app.staticTexts.containing(NSPredicate(format:"label CONTAINS 'Practice ended'")).firstMatch.waitForExistence(timeout:10))
        app.navigationBars.buttons.firstMatch.tap()
        tapVisible(app.buttons["cycle-module-writing"])
        let editor=app.textViews["Writing response"];tapVisible(editor);editor.typeText("fixture-token is appropriate because this is a structural test.")
        tapVisible(app.buttons["Submit for assessment"])
        for _ in 0..<20 {
            if app.staticTexts["Content and reasoning"].exists { break }
            let poll=app.buttons["Check assessment"]
            if poll.waitForExistence(timeout:2) { tapVisible(poll) }
            try await Task.sleep(for:.seconds(1))
        }
        XCTAssertTrue(app.staticTexts["Content and reasoning"].exists)
        let canonical=try await api("GET","/v1/cycles/"+id) as! [String:Any]
        XCTAssertEqual(canonical["state"] as? String,"completed")
        XCTAssertEqual(canonical["required_modules"] as? [String],["listening","reading","speaking","writing"])
        let result=try XCTUnwrap(canonical["result"] as? [String:Any])
        let score=try XCTUnwrap(result["score"] as? [String:Int])
        XCTAssertEqual(score["numerator"],score["denominator"])
        // Synthetic tone proves transport/player/state integration, never Mandarin quality.
    }

}
