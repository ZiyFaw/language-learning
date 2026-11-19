import XCTest

/// Runs against the bundled library and a dedicated test account on the device.
@MainActor final class PersonalPracticeJourneys: XCTestCase {
    private var app: XCUIApplication!
    private let word = "personal-word-e000601"

    override func setUpWithError() throws {
        continueAfterFailure = true
        app = XCUIApplication()
    }

    override func tearDownWithError() throws {
        guard let app else { return }
        if (testRun?.failureCount ?? 0) > 0 {
            let attachment = XCTAttachment(screenshot: app.screenshot())
            attachment.lifetime = .keepAlways
            add(attachment)
        }
        app.terminate()
    }

    func testFourSkillsAndRelaunchWithoutSignIn() throws {
        try launch(reset: true)
        XCTAssertFalse(app.buttons["Sign in securely"].exists)
        XCTAssertTrue(app.staticTexts["47 practice words · Draft lessons"].exists)
        try pickWord()

        try openSkill("listening")
        try tap("personal-answer-0")
        XCTAssertFalse(element("personal-check-answer").isEnabled)
        try tap("personal-play-audio")
        try tap("personal-check-answer")
        try show("personal-answer-explanation")
        try tap("personal-practice-again")
        try tap("personal-answer-0")
        XCTAssertFalse(element("personal-check-answer").isEnabled)
        try back()

        try openSkill("reading")
        try show("personal-reading-passage")
        try tap("personal-answer-1")
        try tap("personal-check-answer")
        try show("personal-answer-result")
        XCTAssertTrue(element("personal-answer-result").label.contains("Keep practicing"))
        try back()

        try openSkill("writing")
        try enterText("I will contact my friend.")
        try tap("personal-show-reference")
        try show("personal-reference")
        try assertHistoryCount(2)
        try tapTab("Words")
        try enterText(" With a reason.")
        try show("personal-show-reference")
        XCTAssertTrue(element("personal-show-reference").isEnabled)
        try tap("personal-show-reference")
        try tap("personal-rate-comfortable")
        try tap("personal-practice-again")
        try tap("Keep typed draft")
        try show("personal-response")
        XCTAssertTrue((element("personal-response").value as? String)?.contains("I will contact my friend.") == true)
        try back()

        try openSkill("speaking")
        try show("personal-speaking-scenario")
        try enterText("I will contact Xiaowang.")
        try tap("personal-show-reference")
        try show("personal-reference")
        try assertHistoryCount(3)
        try tapTab("Words")
        try tap("personal-rate-review")
        try show("personal-practice-saved")
        try assertHistoryCount(4)

        app.terminate()
        try launch(reset: false)
        try assertHistoryCount(4)
        try pickWord()
        try openSkill("reading")
        try show("personal-answer-1")
        let restoredAnswer = element("personal-answer-1")
        XCTAssertTrue(restoredAnswer.isSelected || (restoredAnswer.value as? String) == "Selected")
        try show("personal-answer-explanation")
        try back()

        try openSkill("writing")
        try show("personal-response")
        XCTAssertTrue((element("personal-response").value as? String)?.contains("I will contact my friend.") == true)
        try show("personal-show-reference")
        XCTAssertTrue(element("personal-show-reference").isEnabled)
    }

    func testSearchAndDeleteLocalPractice() throws {
        try launch(reset: true)
        try tapTab("Words")
        let search = app.searchFields.firstMatch
        try require(search.waitForExistence(timeout: 5), "Words search is available")
        search.tap()
        search.typeText("lianxi")
        try tap(word)
        try openSkill("reading")
        try tap("personal-answer-0")
        try tap("personal-check-answer")
        try assertHistoryCount(1)

        try tapTab("Settings")
        try tap("personal-delete-data")
        let delete = app.alerts.buttons["Delete practice data"]
        try require(delete.waitForExistence(timeout: 5), "Deletion requires confirmation")
        delete.tap()
        try assertHistoryCount(0)
        try pickWord()
        try openSkill("reading")
        try show("personal-check-answer")
        XCTAssertFalse(element("personal-check-answer").isEnabled)
    }

    private func launch(reset: Bool) throws {
        app.launchArguments = ["--personal-practice-test"]
        if reset { app.launchArguments.append("--personal-practice-reset") }
        app.launch()
        try require(element("personal-home").waitForExistence(timeout: 10), "Personal practice opens directly")
    }

    private func pickWord() throws {
        try tapTab("Words")
        try tap(word)
    }

    private func openSkill(_ skill: String) throws {
        try tap("personal-module-\(skill)")
    }

    private func assertHistoryCount(_ count: Int) throws {
        try tapTab("History")
        try show("personal-history-count")
        let expected = count == 1 ? "1 completed practice exercise" : "\(count) completed practice exercises"
        XCTAssertEqual(element("personal-history-count").label, expected)
    }

    private func tapTab(_ title: String) throws {
        let tab = app.tabBars.buttons[title]
        try require(tab.waitForExistence(timeout: 5), "The \(title) tab is available")
        tab.tap()
    }

    private func back() throws {
        let button = app.navigationBars.buttons.firstMatch
        try require(button.isHittable, "A back button is available")
        button.tap()
    }

    private func enterText(_ text: String) throws {
        try show("personal-response")
        let editor = app.textViews["personal-response"]
        try require(editor.isHittable, "The response editor is visible")
        editor.tap()
        editor.typeText(text)
        let done = app.buttons["personal-done-editing"]
        if done.isHittable { done.tap() }
    }

    private func element(_ identifier: String) -> XCUIElement {
        app.descendants(matching: .any)[identifier].firstMatch
    }

    private func tap(_ identifier: String) throws {
        try show(identifier)
        let target = element(identifier)
        try require(target.isEnabled, "\(identifier) is enabled")
        target.tap()
    }

    private func show(_ identifier: String) throws {
        let target = element(identifier)
        if target.isHittable || (target.waitForExistence(timeout: 1) && target.isHittable) { return }
        for _ in 0..<6 {
            scroll(up: true)
            if target.isHittable { return }
        }
        for _ in 0..<8 {
            scroll(up: false)
            if target.isHittable { return }
        }
        try require(false, "\(identifier) is visible")
    }

    private func scroll(up: Bool) {
        // Start near the list edge to avoid scrolling inside a text editor.
        let top = app.coordinate(withNormalizedOffset: CGVector(dx: 0.92, dy: 0.21))
        let bottom = app.coordinate(withNormalizedOffset: CGVector(dx: 0.92, dy: 0.74))
        if up { bottom.press(forDuration: 0.05, thenDragTo: top) }
        else { top.press(forDuration: 0.05, thenDragTo: bottom) }
    }

    private enum JourneyFailure: Error { case failed }
    private func require(_ condition: Bool, _ message: String, file: StaticString = #filePath, line: UInt = #line) throws {
        guard condition else {
            XCTFail(message, file: file, line: line)
            throw JourneyFailure.failed
        }
    }
}
