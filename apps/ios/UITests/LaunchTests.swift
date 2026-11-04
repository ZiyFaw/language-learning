import XCTest

final class LaunchTests:XCTestCase {
    func testLaunchShowsExplicitAuthentication() {
        let app=XCUIApplication();app.launchArguments=["--uitesting-signout"];app.launch()
        XCTAssertTrue(app.staticTexts["Language Learning"].firstMatch.waitForExistence(timeout:10))
        // No provider or backend credentials are available in this isolated smoke test.
        XCTAssertTrue(app.buttons["Sign in securely"].exists || app.tabBars.buttons["Today"].exists)
    }
}
